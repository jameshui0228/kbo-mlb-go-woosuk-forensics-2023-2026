#!/usr/bin/env python3
"""
고우석 MLB 실패 원인 및 5일 뒤 KBO 복귀 폭격 3D 트래킹·호크아이 정밀 해부 파이프라인
2023 KBO (800구) -> 2024–2026 MiLB/AAA (Statcast + Game Logs) -> 2026 MLB (86구) -> 2026.09 KBO 복귀 (314구)
Author: Changmin Heo (허창민, KU-SDA)
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
import time
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "outputs"
DATA_DIR = OUT_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

KBO_PBP_DIR = Path(os.environ.get("KBO_PBP_DIR", "data/hf_kbo_pbp"))
KBO_STUFF_CSV = Path(os.environ.get("KBO_STUFF_CSV", "data/kbo_stuff_location_pitching_plus_2023_2026.csv"))
STATIZ_DIR = Path(os.environ.get("STATIZ_DIR", "data/statiz_tables"))
MLB_DIR = Path(os.environ.get("MLB_DIR", "data/mlb_league_scan"))
MLB_TX_CSV = Path(os.environ.get("MLB_TX_CSV", "data/mlb_all_pitchers_transactions_il_options_waivers_2024_2026.csv"))

PLAYER_MLBAM = 808970
PLAYER_KBO_NAME = "고우석"


def fetch_json(url: str) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def extract_game_pitches(game_pk: int, date_str: str, level: str, team_name: str, opp_name: str) -> list[dict[str, Any]]:
    fields = "liveData,plays,allPlays,matchup,pitcher,id,batSide,code,batter,fullName,result,event,about,inning,playEvents,isPitch,pitchData,coordinates,breaks,strikeZoneTop,strikeZoneBottom,startSpeed,extension,hitData,launchSpeed,launchAngle,totalDistance,details,type,description,call"
    url = f"https://statsapi.mlb.com/api/v1.1/game/{game_pk}/feed/live?fields={fields}"
    feed = fetch_json(url)
    rows: list[dict[str, Any]] = []
    for play in feed.get("liveData", {}).get("plays", {}).get("allPlays", []):
        if play.get("matchup", {}).get("pitcher", {}).get("id") != PLAYER_MLBAM:
            continue
        stand = play.get("matchup", {}).get("batSide", {}).get("code")
        batter = play.get("matchup", {}).get("batter", {}).get("fullName")
        event = play.get("result", {}).get("event", "")
        inning = play.get("about", {}).get("inning")
        p_events = [ev for ev in play.get("playEvents", []) if ev.get("isPitch")]
        for idx, ev in enumerate(p_events):
            pd_ = ev.get("pitchData", {})
            coords = pd_.get("coordinates", {})
            brks = pd_.get("breaks", {})
            hd = ev.get("hitData", {})
            det = ev.get("details", {})
            call_code = det.get("call", {}).get("code", "")
            desc = det.get("description", "")
            sz_top = pd_.get("strikeZoneTop")
            sz_bot = pd_.get("strikeZoneBottom")
            px = coords.get("pX")
            pz = coords.get("pZ")
            in_zone = (
                px is not None
                and pz is not None
                and sz_top is not None
                and sz_bot is not None
                and abs(px) <= 0.83
                and sz_bot <= pz <= sz_top
            )
            is_swing = call_code in {"S", "F", "T", "X", "D", "E", "W", "L", "M", "Q", "R"} or any(
                k in desc for k in ["Swinging", "Foul", "In play"]
            )
            is_whiff = call_code in {"S", "W", "T", "M"} or "Swinging Strike" in desc or "Missed Bunt" in desc
            is_called_strike = call_code == "C" or desc == "Called Strike"
            # Compute VAA from coordinates if available
            vy0 = coords.get("vY0")
            vz0 = coords.get("vZ0")
            ay = coords.get("aY")
            az = coords.get("aZ")
            y0 = coords.get("y0", 50.0)
            vaa_deg = np.nan
            if all(v is not None for v in [vy0, vz0, ay, az]):
                disc = vy0**2 - 2.0 * ay * (y0 - 1.4167)
                if disc > 0 and ay != 0:
                    t_p = (-vy0 - np.sqrt(disc)) / ay
                    vy_p = vy0 + ay * t_p
                    vz_p = vz0 + az * t_p
                    vaa_deg = float(np.degrees(np.arctan2(vz_p, -vy_p)))
            rows.append(
                {
                    "level": level,
                    "game_pk": game_pk,
                    "date": date_str,
                    "team": team_name,
                    "opponent": opp_name,
                    "inning": inning,
                    "batter": batter,
                    "stand": stand,
                    "pitch_type": det.get("type", {}).get("code"),
                    "pitch_name": det.get("type", {}).get("description"),
                    "call_code": call_code,
                    "description": desc,
                    "in_zone": int(bool(in_zone)),
                    "is_swing": int(bool(is_swing)),
                    "is_whiff": int(bool(is_whiff)),
                    "is_csw": int(bool(is_whiff or is_called_strike)),
                    "velo_mph": pd_.get("startSpeed"),
                    "ext_ft": pd_.get("extension"),
                    "ivb_in": brks.get("breakVerticalInduced"),
                    "hb_in": brks.get("breakHorizontal"),
                    "spin_rpm": brks.get("spinRate"),
                    "rel_x": coords.get("x0"),
                    "rel_z": coords.get("z0"),
                    "plate_x": px,
                    "plate_z": pz,
                    "sz_top": sz_top,
                    "sz_bot": sz_bot,
                    "vaa_deg": vaa_deg,
                    "ev_mph": hd.get("launchSpeed"),
                    "la_deg": hd.get("launchAngle"),
                    "hit_dist_ft": hd.get("totalDistance"),
                    "event": event if idx == len(p_events) - 1 else "",
                }
            )
    return rows


def compute_kbo_3d_aligned(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    num_cols = [
        "release_speed_kmh",
        "release_pos_x",
        "release_pos_y",
        "release_pos_z",
        "vx0",
        "vy0",
        "vz0",
        "ax",
        "ay",
        "az",
        "plate_x",
        "plate_z",
        "sz_top",
        "sz_bot",
    ]
    for c in num_cols:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    # Propagate all KBO 2023 (y0=50) and 2026 (y0=55) coordinates to common release plane y_rel=54.3 ft
    y_rel = 54.3
    y0 = d["release_pos_y"]
    disc_r = np.maximum(d["vy0"] ** 2 - 2.0 * d["ay"] * (y0 - y_rel), 0.0)
    t_r = (-d["vy0"] - np.sqrt(disc_r)) / d["ay"]
    d["rel_x_54"] = d["release_pos_x"] + d["vx0"] * t_r + 0.5 * d["ax"] * t_r**2
    d["rel_z_54"] = d["release_pos_z"] + d["vz0"] * t_r + 0.5 * d["az"] * t_r**2
    vx_r = d["vx0"] + d["ax"] * t_r
    vy_r = d["vy0"] + d["ay"] * t_r
    vz_r = d["vz0"] + d["az"] * t_r
    d["velo_mph_rel"] = np.sqrt(vx_r**2 + vy_r**2 + vz_r**2) * 0.68181818
    disc_p = np.maximum(vy_r**2 - 2.0 * d["ay"] * (y_rel - 1.4167), 0.0)
    t_flight = (-vy_r - np.sqrt(disc_p)) / d["ay"]
    d["ivb_in"] = 0.5 * (d["az"] + 32.174) * (t_flight**2) * 12.0
    d["hb_in"] = 0.5 * d["ax"] * (t_flight**2) * 12.0
    vy_p = vy_r + d["ay"] * t_flight
    vz_p = vz_r + d["az"] * t_flight
    d["vaa_deg"] = np.degrees(np.arctan2(vz_p, -vy_p))
    # Pitch outcomes in HF KBO PBP: S=whiff, T=called strike, F=foul, H=in-play, B=ball
    pr = d["pitch_result"].astype(str)
    d["in_zone"] = ((d["plate_x"].abs() <= 0.83) & (d["plate_z"] >= d["sz_bot"]) & (d["plate_z"] <= d["sz_top"])).astype(int)
    d["is_swing"] = pr.isin(["S", "F", "H"]).astype(int)
    d["is_whiff"] = (pr == "S").astype(int)
    d["is_csw"] = pr.isin(["S", "T"]).astype(int)
    return d


def main() -> None:
    print("1. Fetching complete US career stats (MLB + MiLB)...")
    career_rows = []
    for sid, sname in [(1, "MLB"), (11, "AAA"), (12, "AA"), (13, "A+"), (14, "A"), (16, "R")]:
        j = fetch_json(f"https://statsapi.mlb.com/api/v1/people/{PLAYER_MLBAM}/stats?stats=yearByYear&group=pitching&sportId={sid}")
        for st in j.get("stats", []):
            for sp in st.get("splits", []):
                s = sp["stat"]
                tm = sp.get("team", {}).get("name", "Combined")
                if tm == "Combined":
                    continue
                career_rows.append(
                    {
                        "season": int(sp["season"]),
                        "level": sname,
                        "team": tm,
                        "G": int(s.get("gamesPitched", 0)),
                        "GS": int(s.get("gamesStarted", 0)),
                        "IP": float(s.get("inningsPitched", 0)),
                        "ERA": float(s.get("era", 0)) if s.get("era") not in (None, "-.--") else np.nan,
                        "WHIP": float(s.get("whip", 0)) if s.get("whip") not in (None, "-.--") else np.nan,
                        "H": int(s.get("hits", 0)),
                        "ER": int(s.get("earnedRuns", 0)),
                        "HR": int(s.get("homeRuns", 0)),
                        "BB": int(s.get("baseOnBalls", 0)),
                        "SO": int(s.get("strikeOuts", 0)),
                        "BAA": float(s.get("avg", 0)) if s.get("avg") not in (None, ".---") else np.nan,
                        "SV": int(s.get("saves", 0)),
                        "HLD": int(s.get("holds", 0)),
                    }
                )
    career_df = pd.DataFrame(career_rows).sort_values(["season", "level", "team"]).reset_index(drop=True)
    career_df.to_csv(DATA_DIR / "go_us_career_splits.csv", index=False, encoding="utf-8-sig")
    print(f"  Saved {len(career_df)} team-level US splits.")

    print("2. Fetching 2026 MLB (4 games) + 2026 AAA (Toledo & St. Paul) exact Hawk-Eye pitch tracking (parallel)...", flush=True)
    jobs: list[tuple[int, str, str, str, str]] = []
    # MLB 2026
    gl_mlb = fetch_json(f"https://statsapi.mlb.com/api/v1/people/{PLAYER_MLBAM}/stats?stats=gameLog&season=2026&group=pitching&sportId=1")
    for sp in gl_mlb["stats"][0]["splits"]:
        jobs.append((sp["game"]["gamePk"], sp["date"], "MLB_2026", sp["team"]["name"], sp["opponent"]["name"]))
    # AAA 2026
    gl_aaa26 = fetch_json(f"https://statsapi.mlb.com/api/v1/people/{PLAYER_MLBAM}/stats?stats=gameLog&season=2026&group=pitching&sportId=11")
    aaa26_games = []
    for sp in gl_aaa26["stats"][0]["splits"]:
        s = sp["stat"]
        aaa26_games.append(
            {
                "date": sp["date"],
                "team": sp["team"]["name"],
                "opponent": sp["opponent"]["name"],
                "game_pk": sp["game"]["gamePk"],
                "IP": s["inningsPitched"],
                "H": int(s["hits"]),
                "ER": int(s["earnedRuns"]),
                "BB": int(s["baseOnBalls"]),
                "SO": int(s["strikeOuts"]),
                "HR": int(s["homeRuns"]),
                "P": int(s["numberOfPitches"]),
            }
        )
        if int(s["numberOfPitches"]) > 0:
            jobs.append((sp["game"]["gamePk"], sp["date"], "AAA_2026", sp["team"]["name"], sp["opponent"]["name"]))

    us_pitches: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(extract_game_pitches, *job) for job in jobs]
        for fut in as_completed(futs):
            us_pitches.extend(fut.result())
    us_pitches.sort(key=lambda r: (r["date"], r["game_pk"], r["inning"] or 0))

    us_p_df = pd.DataFrame(us_pitches)
    us_p_df.to_csv(DATA_DIR / "go_2026_us_hawkeye_pitches.csv", index=False, encoding="utf-8-sig")
    aaa26_g_df = pd.DataFrame(aaa26_games)
    aaa26_g_df.to_csv(DATA_DIR / "go_2026_aaa_gamelogs.csv", index=False, encoding="utf-8-sig")
    print(f"  Fetched {len(us_p_df)} total 2026 US Hawk-Eye pitches (MLB={(us_p_df['level']=='MLB_2026').sum()}, AAA={(us_p_df['level']=='AAA_2026').sum()}).")

    # Compare 2026 Toledo (pre-callup) vs MLB (July 9-20) vs St. Paul (post-suspension) pitch physics!
    us_p_df["phase"] = np.where(
        us_p_df["level"] == "MLB_2026",
        "2_MLB_MIN (7/9-7/20)",
        np.where(us_p_df["team"].str.contains("Toledo"), "1_AAA_Toledo (3/29-7/1)", "3_AAA_StPaul (8/4-8/27)"),
    )
    phase_all = (
        us_p_df.groupby("phase")
        .agg(
            pitches=("velo_mph", "count"),
            ff_pct=("pitch_type", lambda s: (s == "FF").mean() * 100),
            sl_pct=("pitch_type", lambda s: s.isin(["SL", "FC"]).mean() * 100),
            cu_pct=("pitch_type", lambda s: (s == "CU").mean() * 100),
            fs_pct=("pitch_type", lambda s: (s == "FS").mean() * 100),
            zone_pct=("in_zone", lambda s: s.mean() * 100),
            whiff_pct=("is_whiff", lambda s: s.sum() / max(us_p_df.loc[s.index, "is_swing"].sum(), 1) * 100),
            csw_pct=("is_csw", lambda s: s.mean() * 100),
            avg_ev=("ev_mph", "mean"),
        )
        .round(2)
    )
    phase_ff = (
        us_p_df[us_p_df["pitch_type"] == "FF"]
        .groupby("phase")
        .agg(
            ff_n=("velo_mph", "count"),
            ff_velo_mph=("velo_mph", "mean"),
            ff_spin_rpm=("spin_rpm", "mean"),
            ff_ivb_in=("ivb_in", "mean"),
            ff_hb_in=("hb_in", "mean"),
            ff_ext_ft=("ext_ft", "mean"),
            ff_rel_x=("rel_x", "mean"),
            ff_rel_z=("rel_z", "mean"),
            ff_vaa_deg=("vaa_deg", "mean"),
            ff_zone_pct=("in_zone", lambda s: s.mean() * 100),
            ff_ev_mph=("ev_mph", "mean"),
        )
        .round(2)
    )
    phase_summary = phase_all.join(phase_ff).reset_index()
    phase_summary.to_csv(DATA_DIR / "go_2026_us_3phase_hawkeye.csv", index=False, encoding="utf-8-sig")
    print("\n=== 2026 US 3-Phase Hawk-Eye Trajectory (Toledo -> MLB -> St. Paul Post-Suspension) ===")
    print(phase_summary.to_string(index=False))

    # 3. KBO 2023 vs KBO Sept 2026 3D Physics + League RP Benchmarks
    print("\n3. Computing KBO 2023 vs KBO Sept 2026 3D tracking & KBO/MLB percentile comparison...")
    kbo_phases = []
    kbo_arsenal_rows = []
    kbo_league_ff_medians = {}
    for yr in [2023, 2026]:
        pbp = pd.read_parquet(KBO_PBP_DIR / f"kbo_pbp_{yr}.parquet")
        g_raw = pbp[pbp["pitcher_name"] == PLAYER_KBO_NAME].copy()
        g = compute_kbo_3d_aligned(g_raw)
        g.to_csv(DATA_DIR / f"go_kbo_{yr}_3d_pitches.csv", index=False, encoding="utf-8-sig")
        ff_lg = compute_kbo_3d_aligned(pbp[pbp["pitch_type"] == "FF"].sample(min(20000, len(pbp[pbp["pitch_type"] == "FF"])), random_state=42))
        kbo_league_ff_medians[yr] = {
            "kmh": round(float(ff_lg["release_speed_kmh"].median()), 2),
            "mph": round(float(ff_lg["velo_mph_rel"].median()), 2),
            "ivb_in": round(float(ff_lg["ivb_in"].median()), 2),
            "vaa_deg": round(float(ff_lg["vaa_deg"].median()), 2),
            "rel_z_54": round(float(ff_lg["rel_z_54"].median()), 2),
        }
        ff_g = g[g["pitch_type"] == "FF"]
        kbo_phases.append(
            {
                "season": f"KBO_{yr}",
                "pitches": int(len(g)),
                "ff_pct": round(float((g["pitch_type"] == "FF").mean() * 100), 1),
                "fc_sl_pct": round(float(g["pitch_type"].isin(["FC", "SL"]).mean() * 100), 1),
                "cu_pct": round(float((g["pitch_type"] == "CU").mean() * 100), 1),
                "fo_pct": round(float(g["pitch_type"].isin(["FO", "FS", "CH"]).mean() * 100), 1),
                "ff_kmh": round(float(ff_g["release_speed_kmh"].mean()), 2),
                "ff_mph": round(float(ff_g["velo_mph_rel"].mean()), 2),
                "ff_ivb_in": round(float(ff_g["ivb_in"].mean()), 2),
                "ff_hb_in": round(float(ff_g["hb_in"].mean()), 2),
                "ff_vaa_deg": round(float(ff_g["vaa_deg"].mean()), 2),
                "ff_rel_x_54": round(float(ff_g["rel_x_54"].mean()), 2),
                "ff_rel_z_54": round(float(ff_g["rel_z_54"].mean()), 2),
                "zone_pct": round(float(g["in_zone"].mean() * 100), 1),
                "whiff_pct": round(float(g["is_whiff"].sum() / max(g["is_swing"].sum(), 1) * 100), 1),
                "csw_pct": round(float(g["is_csw"].mean() * 100), 1),
            }
        )
        for pt, grp in g.groupby("pitch_type"):
            kbo_arsenal_rows.append(
                {
                    "season": f"KBO_{yr}",
                    "pitch_type": pt,
                    "n": int(len(grp)),
                    "usage_pct": round(float(len(grp) / len(g) * 100), 1),
                    "kmh": round(float(grp["release_speed_kmh"].mean()), 2),
                    "mph": round(float(grp["velo_mph_rel"].mean()), 2),
                    "ivb_in": round(float(grp["ivb_in"].mean()), 2),
                    "hb_in": round(float(grp["hb_in"].mean()), 2),
                    "vaa_deg": round(float(grp["vaa_deg"].mean()), 2),
                    "rel_x_54": round(float(grp["rel_x_54"].mean()), 2),
                    "rel_z_54": round(float(grp["rel_z_54"].mean()), 2),
                    "zone_pct": round(float(grp["in_zone"].mean() * 100), 1),
                    "whiff_pct": round(float(grp["is_whiff"].sum() / max(grp["is_swing"].sum(), 1) * 100), 1),
                    "csw_pct": round(float(grp["is_csw"].mean() * 100), 1),
                }
            )
    pd.DataFrame(kbo_phases).to_csv(DATA_DIR / "go_kbo_2023_vs_2026_3d.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(kbo_arsenal_rows).to_csv(DATA_DIR / "go_kbo_arsenal_2023_2026.csv", index=False, encoding="utf-8-sig")

    # 4. MLB 2026 RP & AAA 2026 Arsenal Cloud Benchmarks (for Fig 1 & Fig 2!)
    fg_mlb = pd.read_csv(MLB_DIR / "fangraphs_mlb_pitchers_stuff_plus_advanced_2023_2026.csv", low_memory=False)
    rp_mlb26 = fg_mlb[(fg_mlb["Season"] == 2026) & (fg_mlb["GS"] == 0) & (fg_mlb["IP"] >= 10)].copy()
    go_mlb = fg_mlb[(fg_mlb["Season"] == 2026) & (fg_mlb["xMLBAMID"] == PLAYER_MLBAM)].iloc[0]

    kbo_st = pd.read_csv(KBO_STUFF_CSV)
    rp_kbo23 = kbo_st[(kbo_st["season"] == 2023) & (kbo_st["role"] == "RP") & (kbo_st["pitches"] >= 200)].copy()
    rp_kbo26 = kbo_st[(kbo_st["season"] == 2026) & (kbo_st["role"] == "RP") & (kbo_st["pitches"] >= 200)].copy()
    go_kbo23 = kbo_st[(kbo_st["season"] == 2023) & (kbo_st["name"] == PLAYER_KBO_NAME)].iloc[0]
    go_kbo26 = kbo_st[(kbo_st["season"] == 2026) & (kbo_st["name"] == PLAYER_KBO_NAME)].iloc[0]

    # MLB 2026 Statcast RHP Pitch Benchmarks from AAA 2026 arsenal file & MLB 360 panel
    aaa_ars26 = pd.read_csv(MLB_DIR / "milb_triple_a_statcast_pitch_arsenals_2026.csv", low_memory=False)
    aaa_ars25 = pd.read_csv(MLB_DIR / "milb_triple_a_statcast_pitch_arsenals_2025.csv", low_memory=False)
    # Save RHP AAA 2026 pitch-shape cloud (pitches >= 100) for FF, SL, FC, CU, FS
    # Filter to RHP via release_pos_x < 0 (catcher view: RHP releases from negative x in Savant!)
    aaa_rhp_cloud = aaa_ars26[(aaa_ars26["release_pos_x"] < 0) & (aaa_ars26["pitches"] >= 80) & (aaa_ars26["pitch_type"].isin(["FF", "SL", "FC", "CU", "FS"]))][
        ["player_id", "player_name", "pitch_type", "pitches", "velocity", "spin_rate", "api_break_z_induced", "api_break_x_arm", "release_extension", "swing_miss_percent", "hardhit_percent", "xwoba", "arm_angle"]
    ].copy()
    aaa_rhp_cloud["ivb_in"] = aaa_rhp_cloud["api_break_z_induced"] * 12.0
    aaa_rhp_cloud["hb_arm_in"] = aaa_rhp_cloud["api_break_x_arm"] * 12.0
    aaa_rhp_cloud.to_csv(DATA_DIR / "aaa_2026_rhp_arsenal_cloud.csv", index=False, encoding="utf-8-sig")

    # Also check MLB 2026 reliever FF & SL benchmarks from local savant_30teams_pitch_types_2026 or mlb_2023_2026_master_pitcher_360_panel
    panel = pd.read_csv(MLB_DIR / "mlb_2023_2026_master_pitcher_360_panel.csv", low_memory=False)
    panel_rp26 = panel[(panel["year"] == 2026) & (panel.get("GS", panel.get("gamesStarted", 0)) == 0)].copy() if "year" in panel.columns else pd.DataFrame()
    if len(panel_rp26) == 0 and "Season" in panel.columns:
        panel_rp26 = panel[(panel["Season"] == 2026) & (panel["GS"] == 0) & (panel["IP"] >= 10)].copy()

    # Check exact MLB FF velo / extension / spin medians in panel_rp26 if available
    mlb_rp_ff_bench = {}
    for col in ["ff_avg_speed", "fastball_avg_speed", "ff_velo", "vFA", "FBv", "release_extension", "ff_avg_spin", "ff_ivb"]:
        if col in panel_rp26.columns:
            s = pd.to_numeric(panel_rp26[col], errors="coerce").dropna()
            if len(s) > 20:
                mlb_rp_ff_bench[col] = round(float(s.median()), 2)
    print("MLB RP panel benchmark cols found:", mlb_rp_ff_bench)
    # Also check fangraphs_mlb columns for vFA or extension
    fg_bench_cols = [c for c in rp_mlb26.columns if any(k in c.lower() for k in ["vfa", "velo", "speed", "ext", "swstr", "csw", "hard", "barrel", "whiff"])]
    print("FG MLB bench cols:", fg_bench_cols[:15])

    # Build A-B-A Percentile Cliff table (KBO 2023 RP -> MLB 2026 RP -> KBO Sept 2026 RP)
    def pct_rank(series: pd.Series, val: float) -> float:
        s = pd.to_numeric(series, errors="coerce").dropna()
        return round(float((s < val).mean() * 100), 1)

    aba_pct_rows = [
        {
            "metric": "Stuff+ (구위+)",
            "kbo_2023_val": round(float(go_kbo23["Stuff_plus"]), 1),
            "kbo_2023_pct": pct_rank(rp_kbo23["Stuff_plus"], float(go_kbo23["Stuff_plus"])),
            "mlb_2026_val": round(float(go_mlb["sp_stuff"]), 1),
            "mlb_2026_pct": pct_rank(rp_mlb26["sp_stuff"], float(go_mlb["sp_stuff"])),
            "kbo_2026_val": round(float(go_kbo26["Stuff_plus"]), 1),
            "kbo_2026_pct": pct_rank(rp_kbo26["Stuff_plus"], float(go_kbo26["Stuff_plus"])),
        },
        {
            "metric": "Location+ (제구+)",
            "kbo_2023_val": round(float(go_kbo23["Location_plus"]), 1),
            "kbo_2023_pct": pct_rank(rp_kbo23["Location_plus"], float(go_kbo23["Location_plus"])),
            "mlb_2026_val": round(float(go_mlb["sp_location"]), 1),
            "mlb_2026_pct": pct_rank(rp_mlb26["sp_location"], float(go_mlb["sp_location"])),
            "kbo_2026_val": round(float(go_kbo26["Location_plus"]), 1),
            "kbo_2026_pct": pct_rank(rp_kbo26["Location_plus"], float(go_kbo26["Location_plus"])),
        },
        {
            "metric": "Pitching+ (종합 투구+)",
            "kbo_2023_val": round(float(go_kbo23["Pitching_plus"]), 1),
            "kbo_2023_pct": pct_rank(rp_kbo23["Pitching_plus"], float(go_kbo23["Pitching_plus"])),
            "mlb_2026_val": round(float(go_mlb["sp_pitching"]), 1),
            "mlb_2026_pct": pct_rank(rp_mlb26["sp_pitching"], float(go_mlb["sp_pitching"])),
            "kbo_2026_val": round(float(go_kbo26["Pitching_plus"]), 1),
            "kbo_2026_pct": pct_rank(rp_kbo26["Pitching_plus"], float(go_kbo26["Pitching_plus"])),
        },
        {
            "metric": "CSW% (콜+헛스윙률)",
            "kbo_2023_val": round(float(go_kbo23["csw_pct"]), 1),
            "kbo_2023_pct": pct_rank(rp_kbo23["csw_pct"], float(go_kbo23["csw_pct"])),
            "mlb_2026_val": round(float(go_mlb["C+SwStr%"]) * 100, 1),
            "mlb_2026_pct": pct_rank(rp_mlb26["C+SwStr%"] * 100, float(go_mlb["C+SwStr%"]) * 100),
            "kbo_2026_val": round(float(go_kbo26["csw_pct"]), 1),
            "kbo_2026_pct": pct_rank(rp_kbo26["csw_pct"], float(go_kbo26["csw_pct"])),
        },
        {
            "metric": "포심 구속 (km/h)",
            "kbo_2023_val": round(float(go_kbo23["ff_v50"]), 1),
            "kbo_2023_pct": pct_rank(rp_kbo23["ff_v50"], float(go_kbo23["ff_v50"])),
            "mlb_2026_val": 152.0,  # 94.47 mph exact MLB Statcast FF avg
            "mlb_2026_pct": pct_rank(aaa_rhp_cloud[aaa_rhp_cloud["pitch_type"] == "FF"]["velocity"], 94.47),
            "kbo_2026_val": round(float(go_kbo26["ff_v50"]), 1),
            "kbo_2026_pct": pct_rank(rp_kbo26["ff_v50"], float(go_kbo26["ff_v50"])),
        },
    ]
    # Also compute exact MLB 2026 RP FF velocity percentile from savant / panel if possible!
    mlb_ff_pct_real = None
    for fn in ["savant_30teams_pitch_types_2026.csv", "mlb_2023_2026_master_pitcher_360_panel.csv"]:
        p = MLB_DIR / fn
        if p.exists():
            tmp = pd.read_csv(p, low_memory=False)
            for c in tmp.columns:
                if "ff_avg_speed" in c.lower() or "ff_velo" in c.lower():
                    sub = tmp[(tmp["season"] == 2026) if "season" in tmp.columns else (tmp["year"] == 2026)] if ("season" in tmp.columns or "year" in tmp.columns) else tmp
                    if "GS" in sub.columns:
                        sub = sub[(sub["GS"] == 0) & (sub["IP"] >= 10)]
                    s = pd.to_numeric(sub[c], errors="coerce").dropna()
                    if len(s) > 50:
                        mlb_ff_pct_real = pct_rank(s, 94.47)
                        print(f"Exact MLB 2026 RP FF velo median ({c}): {s.median():.2f} mph ({s.median()*1.609344:.1f} km/h), Go 94.47 mph pct = {mlb_ff_pct_real}% (n={len(s)})")
                        aba_pct_rows[-1]["mlb_2026_pct"] = mlb_ff_pct_real
                        break
    aba_df = pd.DataFrame(aba_pct_rows)
    aba_df.to_csv(DATA_DIR / "go_aba_percentile_cliff.csv", index=False, encoding="utf-8-sig")
    print("\n=== A-B-A Percentile Cliff ===")
    print(aba_df.to_string(index=False))

    # 5. MLB 2026 Pitch-Type Breakdown (86 pitches + FanGraphs Stuff+/Location+/Pitching+)
    mlb_p = us_p_df[us_p_df["level"] == "MLB_2026"].copy()
    fg_pitch_map = {
        "FF": (float(go_mlb["sp_s_FF"]), float(go_mlb["sp_l_FF"]), float(go_mlb["sp_p_FF"]), pct_rank(rp_mlb26["sp_s_FF"], float(go_mlb["sp_s_FF"]))),
        "SL": (float(go_mlb["sp_s_SL"]), float(go_mlb["sp_l_SL"]), float(go_mlb["sp_p_SL"]), pct_rank(rp_mlb26["sp_s_SL"], float(go_mlb["sp_s_SL"]))),
        "CU": (float(go_mlb["sp_s_CU"]), float(go_mlb["sp_l_CU"]), float(go_mlb["sp_p_CU"]), pct_rank(rp_mlb26["sp_s_CU"], float(go_mlb["sp_s_CU"]))),
        "FS": (float(go_mlb["sp_s_FS"]), float(go_mlb["sp_l_FS"]), float(go_mlb["sp_p_FS"]), pct_rank(rp_mlb26["sp_s_FS"], float(go_mlb["sp_s_FS"]))),
    }
    mlb_ars = []
    for pt in ["FF", "SL", "CU", "FS"]:
        grp = mlb_p[mlb_p["pitch_type"] == pt]
        st_p, loc_p, pit_p, st_pct = fg_pitch_map[pt]
        mlb_ars.append(
            {
                "pitch_type": pt,
                "n": int(len(grp)),
                "usage_pct": round(float(len(grp) / len(mlb_p) * 100), 1),
                "velo_mph": round(float(grp["velo_mph"].mean()), 2),
                "velo_kmh": round(float(grp["velo_mph"].mean() * 1.609344), 1),
                "ivb_in": round(float(grp["ivb_in"].mean()), 2),
                "hb_in": round(float(grp["hb_in"].mean()), 2),
                "spin_rpm": round(float(grp["spin_rpm"].mean()), 0),
                "ext_ft": round(float(grp["ext_ft"].mean()), 2),
                "rel_x": round(float(grp["rel_x"].mean()), 2),
                "rel_z": round(float(grp["rel_z"].mean()), 2),
                "vaa_deg": round(float(grp["vaa_deg"].mean()), 2),
                "zone_pct": round(float(grp["in_zone"].mean() * 100), 1),
                "whiff_pct": round(float(grp["is_whiff"].sum() / max(grp["is_swing"].sum(), 1) * 100), 1),
                "csw_pct": round(float(grp["is_csw"].mean() * 100), 1),
                "avg_ev_mph": round(float(grp["ev_mph"].mean()), 1) if grp["ev_mph"].notna().any() else np.nan,
                "mlb_stuff_plus": round(st_p, 1),
                "mlb_stuff_pct": st_pct,
                "mlb_loc_plus": round(loc_p, 1),
                "mlb_pitching_plus": round(pit_p, 1),
            }
        )
    mlb_ars_df = pd.DataFrame(mlb_ars)
    mlb_ars_df.to_csv(DATA_DIR / "go_2026_mlb_arsenal_audit.csv", index=False, encoding="utf-8-sig")
    print("\n=== MLB 2026 Arsenal Audit (86 pitches) ===")
    print(mlb_ars_df.to_string(index=False))

    # 6. Check KBO 2026 Top Relievers vs MLB-ready thresholds (who in KBO 2026 actually avoids Go's trap?)
    # Check 2026 KBO RPs with >= 300 pitches in kbo_pbp_2026 & kbo_stuff_location_pitching_plus
    pbp26 = pd.read_parquet(KBO_PBP_DIR / "kbo_pbp_2026.parquet")
    ff26 = compute_kbo_3d_aligned(pbp26[pbp26["pitch_type"] == "FF"].copy())
    ff26_by_p = (
        ff26.groupby("pitcher_name")
        .agg(ff_n=("release_speed_kmh", "count"), ff_kmh=("release_speed_kmh", "mean"), ff_ivb=("ivb_in", "mean"), ff_vaa=("vaa_deg", "mean"), ff_rel_z=("rel_z_54", "mean"))
        .reset_index()
    )
    kbo26_rp_scan = rp_kbo26.merge(ff26_by_p, left_on="name", right_on="pitcher_name", how="left")
    top_kbo_rp = kbo26_rp_scan[kbo26_rp_scan["ff_n"] >= 100].sort_values("ff_v50", ascending=False).head(15)
    top_kbo_rp[["name", "team", "ERA", "FIP", "ff_v50", "ff_ivb", "ff_vaa", "Stuff_plus", "Pitching_plus", "whiff_pct"]].to_csv(
        DATA_DIR / "kbo_2026_top_velocity_rps.csv", index=False, encoding="utf-8-sig"
    )
    print("\n=== Top 10 KBO 2026 Velocity Relievers (for MLB-Translation Context) ===")
    print(top_kbo_rp[["name", "team", "ff_v50", "ff_ivb", "ff_vaa", "Stuff_plus", "Pitching_plus"]].head(10).round(2).to_string(index=False))

    # 7. Save Master Verified JSON
    mlb_platoon = pd.read_csv(MLB_DIR / "mlb_pitcher_platoon_risp_ne_2023_2026.csv")
    go_plat = mlb_platoon[(mlb_platoon["year"] == 2026) & (mlb_platoon["player_id"] == PLAYER_MLBAM)]
    summary = {
        "as_of": "2026-12-06",
        "player": {"name_ko": "고우석", "name_en": "Woo-Suk Go", "mlbam_id": PLAYER_MLBAM, "kbo_id": 67119, "height": "5'11\" (180cm)", "birthDate": "1998-08-06"},
        "kbo_league_ff_medians": kbo_league_ff_medians,
        "kbo_2023_vs_2026": kbo_phases,
        "aba_percentile_cliff": aba_pct_rows,
        "mlb_2026_arsenal": mlb_ars,
        "us_2026_3phase": phase_summary.to_dict("records"),
        "mlb_2026_platoon": go_plat[["split_code", "atBats", "hits", "doubles", "homeRuns", "strikeOuts", "baseOnBalls", "avg", "obp", "slg", "ops"]].to_dict("records"),
        "mlb_2026_rp_benchmarks": {
            "n_rp": int(len(rp_mlb26)),
            "stuff_median": round(float(rp_mlb26["sp_stuff"].median()), 2),
            "loc_median": round(float(rp_mlb26["sp_location"].median()), 2),
            "pitching_median": round(float(rp_mlb26["sp_pitching"].median()), 2),
            "ff_stuff_median": round(float(rp_mlb26["sp_s_FF"].median()), 2),
            "sl_stuff_median": round(float(rp_mlb26["sp_s_SL"].median()), 2),
            "cu_stuff_median": round(float(rp_mlb26["sp_s_CU"].median()), 2),
        },
        "kbo_rp_benchmarks": {
            "2023_n": int(len(rp_kbo23)),
            "2023_ff_v50_med": round(float(rp_kbo23["ff_v50"].median()), 2),
            "2023_stuff_med": round(float(rp_kbo23["Stuff_plus"].median()), 2),
            "2026_n": int(len(rp_kbo26)),
            "2026_ff_v50_med": round(float(rp_kbo26["ff_v50"].median()), 2),
            "2026_stuff_med": round(float(rp_kbo26["Stuff_plus"].median()), 2),
        },
    }
    (OUT_DIR / "go_woosuk_forensics_verified.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\nSaved verified JSON -> outputs/go_woosuk_forensics_verified.json")


if __name__ == "__main__":
    main()
