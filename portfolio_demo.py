#!/usr/bin/env python3
"""
Standalone verification & summary demo for the Woo-Suk Go KBO–MLB 3D Forensics study (2023–2026).
Reads only exported CSVs and outputs/go_woosuk_forensics_verified.json with zero external raw-data dependencies.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VERIFIED_JSON = ROOT / "outputs" / "go_woosuk_forensics_verified.json"
DATA_DIR = ROOT / "outputs" / "data"


def main() -> None:
    d = json.loads(VERIFIED_JSON.read_text(encoding="utf-8"))
    csvs = sorted(DATA_DIR.glob("*.csv"))

    print("=" * 80)
    print("WOO-SUK GO KBO–MLB 3D & HAWK-EYE FORENSICS — STANDALONE VERIFICATION SUMMARY")
    print("=" * 80)
    print(f"As of: {d['as_of']} | Player: {d['player']['name_en']} (MLBAM {d['player']['mlbam_id']}) | Tracked CSVs: {len(csvs)}")
    print()

    print("[1] A–B–A LEAGUE PERCENTILE CLIFF (KBO 2023 -> MLB 2026 -> KBO Sept 2026)")
    print(f"  {'Metric':<24} {'KBO 2023':>16} {'MLB 2026':>16} {'KBO 2026 (5d)':>16}")
    for r in d["aba_percentile_cliff"]:
        print(
            f"  {r['metric']:<24} "
            f"{r['kbo_2023_val']:>6.1f} ({r['kbo_2023_pct']:>4.1f}%) "
            f"{r['mlb_2026_val']:>6.1f} ({r['mlb_2026_pct']:>4.1f}%) "
            f"{r['kbo_2026_val']:>6.1f} ({r['kbo_2026_pct']:>4.1f}%)"
        )
    print()

    print("[2] MLB 2026 ARSENAL AUTOPSY (86 HAWK-EYE PITCHES + FANGRAPHS STUFF+)")
    print(f"  {'Pitch':<6} {'Use%':>6} {'Velo':>6} {'iVB':>6} {'HB':>6} {'Stuff+':>7} {'Pit+':>7} {'Whiff%':>7} {'AvgEV':>7}")
    for r in d["mlb_2026_arsenal"]:
        print(
            f"  {r['pitch_type']:<6} {r['usage_pct']:>5.1f}% {r['velo_mph']:>6.1f} "
            f"{r['ivb_in']:>+6.1f} {r['hb_in']:>+6.1f} {r['mlb_stuff_plus']:>7.1f} "
            f"{r['mlb_pitching_plus']:>7.1f} {r['whiff_pct']:>6.1f}% {r['avg_ev_mph']:>6.1f}"
        )
    print()

    print("[3] 2026 US 3-PHASE HAWK-EYE (PRE vs POST JULY 25 SUSPENSION)")
    for r in d["us_2026_3phase"]:
        print(
            f"  {r['phase']:<26} P={r['pitches']:>3} | FF {r['ff_velo_mph']:.1f}mph · {r['ff_spin_rpm']:.0f}rpm · iVB {r['ff_ivb_in']:.1f}in "
            f"| Zone {r['zone_pct']:.1f}% | SL {r['sl_pct']:.1f}% | CSW {r['csw_pct']:.1f}%"
        )
    print()

    print("[4] MLB 2026 PLATOON SPLITS")
    for r in d["mlb_2026_platoon"]:
        if r["split_code"] in {"vl", "vr"}:
            side = "vs LHB" if r["split_code"] == "vl" else "vs RHB"
            print(
                f"  {side:<8}: {r['atBats']:>2} AB, {r['hits']} H ({r['doubles']} 2B, {r['homeRuns']} HR), "
                f"{r['strikeOuts']} K / {r['baseOnBalls']} BB | OPS {r['ops']:.3f}"
            )
    print()

    print("[5] KBO 2023 vs SEPT 2026 3D BIOMECHANICAL UPGRADE (y = 54.3 ft)")
    for r in d["kbo_2023_vs_2026"]:
        print(
            f"  {r['season']:<10} ({r['pitches']:>3}p): rel_z={r['ff_rel_z_54']:.2f}ft | VAA={r['ff_vaa_deg']:.2f}deg | "
            f"FF={r['ff_pct']:.1f}% FO={r['fo_pct']:.1f}% | Whiff={r['whiff_pct']:.1f}% CSW={r['csw_pct']:.1f}%"
        )
    print("=" * 80)


if __name__ == "__main__":
    main()
