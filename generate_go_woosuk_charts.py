#!/usr/bin/env python3
"""
고우석 MLB 실패 원인 및 5일 뒤 KBO 복귀 폭격 해부 — R&D 시각화 4종 (PNG 300 DPI + SVG)
Tufte / FanGraphs / Upshot aesthetic. KBO/Statiz native terminology, zero overlaps, zero tildes.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd

plt.rcParams["font.family"] = "AppleGothic"
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.facecolor"] = "#FFFFFF"
plt.rcParams["axes.facecolor"] = "#FFFFFF"
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.linewidth"] = 0.8
plt.rcParams["grid.color"] = "#E2E8F0"
plt.rcParams["grid.linewidth"] = 0.65
plt.rcParams["xtick.color"] = "#334155"
plt.rcParams["ytick.color"] = "#334155"
plt.rcParams["text.color"] = "#0F172A"

NAVY = "#1B365D"
COBALT = "#2563EB"
SKY = "#60A5FA"
SLATE = "#64748B"
LIGHT_SLATE = "#94A3B8"
CRIMSON = "#B91C1C"
TEAL = "#0F766E"
AMBER = "#B45309"


def clean_ax(ax: plt.Axes) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.tick_params(axis="both", length=3, width=0.7, labelsize=8.6)


def save_fig(fig: plt.Figure, out_base: Path) -> None:
    fig.savefig(out_base.with_suffix(".png"), dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    fig.savefig(out_base.with_suffix(".svg"), bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    print(f"Saved {out_base.name}.png & .svg")


def make_fig1(aba: pd.DataFrame, fig_dir: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(14.6, 5.7), gridspec_kw={"width_ratios": [1.12, 1.05]})
    fig.subplots_adjust(wspace=0.33, top=0.77, bottom=0.14)

    # Panel A: A-B-A League Percentile Cliff (KBO 2023 -> MLB 2026 -> KBO 2026 Sept Return)
    ax = axes[0]
    clean_ax(ax)
    x = np.array([0, 1, 2])
    styles = {
        "Stuff+ (구위+)": (CRIMSON, "-", 2.8, "o", "구위+ (Stuff+)"),
        "CSW% (콜+헛스윙률)": (NAVY, "-", 2.5, "s", "CSW%"),
        "Pitching+ (종합 투구+)": (TEAL, "-", 2.3, "^", "종합 투구+ (Pitching+)"),
        "포심 구속 (km/h)": (AMBER, "-", 2.3, "D", "포심 구속"),
        "Location+ (제구+)": (SLATE, "--", 1.8, "o", "제구+ (Location+)"),
    }
    ax.axhspan(0, 10, color="#FEE2E2", alpha=0.45, zorder=0)
    ax.axhspan(90, 100, color="#DCFCE7", alpha=0.40, zorder=0)
    ax.axhline(50, color="#94A3B8", linestyle=":", lw=0.9, zorder=1)
    ax.text(0.42, 5, "하위 10%", fontsize=7.4, color=CRIMSON, alpha=0.85, va="center", ha="center", fontweight="bold")
    ax.text(0.42, 95, "상위 10%", fontsize=7.4, color=TEAL, alpha=0.85, va="center", ha="center", fontweight="bold")

    short_l = {
        "Stuff+ (구위+)": "구위+",
        "CSW% (콜+헛스윙률)": "CSW%",
        "Pitching+ (종합 투구+)": "종합투구+",
        "포심 구속 (km/h)": "포심 구속",
        "Location+ (제구+)": "제구+",
    }
    y_pos_l = {
        "Stuff+ (구위+)": 100.5,
        "포심 구속 (km/h)": 94.5,
        "CSW% (콜+헛스윙률)": 88.2,
        "Pitching+ (종합 투구+)": 82.0,
        "Location+ (제구+)": 41.7,
    }
    y_pos_r = {
        "CSW% (콜+헛스윙률)": 102.0,
        "포심 구속 (km/h)": 96.0,
        "Pitching+ (종합 투구+)": 90.0,
        "Stuff+ (구위+)": 80.6,
        "Location+ (제구+)": 69.4,
    }

    for _, r in aba.iterrows():
        m = r["metric"]
        col, ls, lw, mk, short = styles[m]
        ys = [float(r["kbo_2023_pct"]), float(r["mlb_2026_pct"]), float(r["kbo_2026_pct"])]
        ax.plot(x, ys, color=col, linestyle=ls, linewidth=lw, marker=mk, markersize=6.4, zorder=4)

        # Left label
        ax.text(-0.08, y_pos_l[m], f"{short_l[m]} {ys[0]:.0f}%", ha="right", va="center", fontsize=7.5, color=col, fontweight="bold")
        # Right label
        ax.text(2.08, y_pos_r[m], f"{ys[2]:.1f}% ({short_l[m]})", ha="left", va="center", fontsize=7.5, color=col, fontweight="bold")

    # Clean non-overlapping MLB (x=1) callouts with subtle white pills
    mlb_callouts = [
        ("포심 구속 (km/h)", 48.0, (1.0, 54.5), "center", "48.0% (152.0km/h)"),
        ("Location+ (제구+)", 33.8, (1.0, 27.5), "center", "제구+ 33.8% (93.9)"),
        ("Pitching+ (종합 투구+)", 4.4, (1.46, 14.5), "left", "종합투구+ 4.4% (82.9)"),
        ("Stuff+ (구위+)", 0.7, (0.54, 14.5), "right", "구위+ 0.7% (82.0)"),
        ("CSW% (콜+헛스윙률)", 0.7, (1.0, -5.8), "center", "CSW% 0.7% (20.9%)"),
    ]
    for m, yv, (tx, ty), ha, txt in mlb_callouts:
        col = styles[m][0]
        if abs(tx - 1.0) > 0.1:
            ax.annotate(
                txt, xy=(1.0, yv), xytext=(tx, ty), ha=ha, va="center", fontsize=7.1, color=col, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.18", facecolor="#FFFFFF", edgecolor=col, alpha=0.92, lw=0.7),
                arrowprops=dict(arrowstyle="-|>", color=col, lw=0.85, shrinkA=2, shrinkB=4), zorder=8,
            )
        else:
            ax.text(
                tx, ty, txt, ha=ha, va="center", fontsize=7.2, color=col, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.16", facecolor="#FFFFFF", edgecolor="none", alpha=0.85), zorder=8,
            )

    ax.set_xticks(x)
    ax.set_xticklabels(["2023 KBO\n(LG · 800구)", "2026.07 MLB\n(미네소타 · 86구)", "2026.09 KBO 복귀\n(LG · 5일 뒤 · 314구)"], fontsize=8.3, fontweight="bold")
    ax.set_xlim(-0.82, 2.95)
    ax.set_ylim(-10.5, 108)
    ax.set_ylabel("리그 불펜 내 백분위 (%, 높을수록 상위)", fontsize=9.0)
    ax.yaxis.grid(True, linestyle="-", alpha=0.6)
    ax.set_title("A. 같은 152km/h의 리그 절벽: KBO 상위 1% → MLB 하위 0.7%", fontsize=10.5, fontweight="bold", loc="left", pad=16)

    # Panel B: Complete 2023–2026 Career ERA Trajectory (KBO -> AA/AAA -> MLB -> St. Paul -> KBO)
    ax = axes[1]
    clean_ax(ax)
    stages = [
        ("2023 KBO LG\n(44.0이닝)", 3.68, NAVY, "FIP 2.80"),
        ("2024 AA 통합\n(31.1이닝)", 8.04, SLATE, "펜사콜라 10.42"),
        ("2024 AAA 잭슨빌\n(21.0이닝)", 4.29, SLATE, "FIP 6.00 · K 15%"),
        ("2025 AAA 통합\n(26.2이닝)", 3.71, COBALT, "스플리터 장착"),
        ("2026 AA 이리\n(13.2이닝)", 0.66, TEAL, "22K / 2BB"),
        ("2026 AAA 털리도\n(27.2이닝)", 2.60, TEAL, "WHIP 0.98 · 0홈런"),
        ("2026.07 MLB 미네소타\n(4.0이닝)", 9.00, CRIMSON, "좌타 OPS 1.616"),
        ("2026.08 AAA 세인트폴\n(징계 후 · 9.1이닝)", 12.54, CRIMSON, "11볼넷 · 8/28 DFA"),
        ("2026.09 KBO LG 복귀\n(5일 뒤 · 23.0이닝)", 1.57, NAVY, "FIP 2.36 · CSW 36%"),
    ]
    y = np.arange(len(stages))[::-1]
    eras = [s[1] for s in stages]
    cols = [s[2] for s in stages]
    ax.barh(y, eras, color=cols, height=0.62, alpha=0.92)
    ax.axvline(4.0, color="#94A3B8", linestyle="--", lw=0.9)
    for yi, (_, era, col, note) in zip(y, stages):
        ax.text(era + 0.25, yi, f"{era:.2f} ({note})", va="center", ha="left", fontsize=7.6, color=col, fontweight="bold" if col in (CRIMSON, NAVY, TEAL) else "normal")

    ax.set_yticks(y)
    ax.set_yticklabels([s[0] for s in stages], fontsize=7.8)
    ax.set_xlabel("평균자책점 (ERA, 낮을수록 우수)", fontsize=9.0)
    ax.set_xlim(0, 19.8)
    ax.set_xticks([0, 3, 6, 9, 12, 15])
    ax.xaxis.grid(True, linestyle="-", alpha=0.65)
    ax.set_title("B. 4년 A–B–A 궤적: 털리도 2.60 → MLB 9.00 → 복귀 1.57", fontsize=10.5, fontweight="bold", loc="left", pad=16)

    fig.suptitle("미국에서 방출된 투수가 5일 뒤 KBO를 폭격한 이유: 실력 저하가 아니라 '리그 구위 절벽'이었다", fontsize=12.4, fontweight="bold", y=0.955, x=0.04, ha="left")
    fig.text(0.04, 0.90, "2023–2026 KBO 3D 트래킹(1,114구) · 2026 MLB 공식 스탯캐스트(86구) · FanGraphs MLB 불펜 293명 vs KBO 불펜 115–134명 비교", fontsize=8.8, color="#475569")
    fig.text(0.04, 0.015, "주: MLB 포심 구속 백분위는 2026 MLB 불펜(10이닝+, n=196, 중앙값 94.6 mph) 기준, 구위+/제구+/종합투구+는 FanGraphs MLB 불펜(n=293) 기준", fontsize=7.8, color="#64748B")
    save_fig(fig, fig_dir / "fig1_aba_league_cliff")


def make_fig2(cloud: pd.DataFrame, mlb_ars: pd.DataFrame, jdata: dict, fig_dir: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(14.6, 5.7), gridspec_kw={"width_ratios": [1.08, 1.05]})
    fig.subplots_adjust(wspace=0.32, top=0.77, bottom=0.14)

    # Panel A: Movement Map (Arm-Side HB vs Induced Vertical Break iVB, inches) — Go MLB 2026 vs US RHP Cloud & MLB Averages
    ax = axes[0]
    clean_ax(ax)
    ax.axhline(0, color="#CBD5E1", lw=0.9, zorder=1)
    ax.axvline(0, color="#CBD5E1", lw=0.9, zorder=1)

    pt_colors = {"FF": CRIMSON, "SL": AMBER, "FC": "#D97706", "CU": COBALT, "FS": TEAL}
    for pt in ["FF", "SL", "CU", "FS"]:
        sub = cloud[cloud["pitch_type"] == pt]
        ax.scatter(sub["hb_arm_in"], sub["ivb_in"], s=14, color=pt_colors[pt], alpha=0.14, edgecolors="none", zorder=2)

    # Shade MLB "Dead Zone" fastball & "Tweener Gyro Cutter" trap zones subtly
    dz = patches.Ellipse((7.2, 13.5), width=7.0, height=5.0, facecolor="#FEE2E2", edgecolor=CRIMSON, linestyle="--", lw=1.0, alpha=0.35, zorder=2)
    ax.add_patch(dz)
    ax.text(11.3, 12.6, "포심 데드존\n(낮은 iVB 구간)", fontsize=7.4, color=CRIMSON, ha="left", va="center", fontweight="bold")

    # Plot MLB 2026 Savant pitch means (hollow diamonds)
    sav = jdata["mlb_2026_savant_pitch_means"]
    for pt, lbl in [("FF", "MLB FF 평균"), ("SL", "MLB SL 평균"), ("CU", "MLB CU 평균"), ("FS", "MLB FS 평균")]:
        m_hb = sav[pt]["hb_arm_in"]
        m_ivb = sav[pt]["ivb_in"]
        ax.scatter([m_hb], [m_ivb], s=68, marker="D", facecolors="#FFFFFF", edgecolors=pt_colors[pt], lw=1.8, zorder=5)

    # Plot Go Woo-suk's 4 MLB pitches (solid large stars; note MLB statsapi breakHorizontal for RHP: positive=arm side! Let's verify sign: FF hb=+6.95, FS hb=+9.02, CU hb=-10.46, SL hb=-0.97 -> YES, positive=arm side!)
    go_notes = {
        "FF": ("고우석 포심(FF)\n94.5mph · iVB 14.9in\nMLB Stuff+ 79.5 (하위 5.8%)", (-7.8, 17.6), "right"),
        "SL": ("고우석 슬라이더/커터(SL)\n90.5mph · 수평 -1.0in (2.5cm 미만)\nMLB Stuff+ 80.9 (하위 1.5%)", (-2.2, 8.8), "right"),
        "CU": ("고우석 커브(CU)\n81.4mph · iVB -13.4in\nMLB Stuff+ 95.0 (최고 구종)", (-2.2, -15.8), "left"),
        "FS": ("고우석 스플리터(FS)\n88.8mph · 피타구속도 77.2mph\nMLB Pitching+ 106.6", (9.2, -1.5), "center"),
    }
    for _, r in mlb_ars.iterrows():
        pt = r["pitch_type"]
        hb, ivb = float(r["hb_in"]), float(r["ivb_in"])
        ax.scatter([hb], [ivb], s=145, marker="*", color=pt_colors[pt], edgecolors="#0F172A", lw=0.8, zorder=7)
        txt, (tx, ty), ha = go_notes[pt]
        ax.annotate(
            txt,
            xy=(hb, ivb),
            xytext=(tx, ty),
            ha=ha,
            va="center",
            fontsize=7.3,
            color=pt_colors[pt],
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.25", facecolor="#FFFFFF", edgecolor=pt_colors[pt], alpha=0.92, lw=0.8),
            arrowprops=dict(arrowstyle="-|>", color=pt_colors[pt], lw=1.1, shrinkA=2, shrinkB=5),
            zorder=8,
        )

    # Legend for star vs diamond
    h_star = plt.Line2D([0], [0], marker="*", color="w", markerfacecolor="#0F172A", markersize=10, label="고우석 2026 MLB (86구)")
    h_diam = plt.Line2D([0], [0], marker="D", color="w", markerfacecolor="#FFFFFF", markeredgecolor="#334155", markeredgewidth=1.5, markersize=6.5, label="2026 MLB 구종별 평균")
    h_dot = plt.Line2D([0], [0], marker="o", color="w", markerfacecolor="#94A3B8", alpha=0.45, markersize=6, label="미국 우완 분포 (AAA 2026)")
    ax.legend(handles=[h_star, h_diam, h_dot], frameon=False, loc="lower left", bbox_to_anchor=(0.0, 1.00), ncol=3, fontsize=7.4, columnspacing=0.8)

    ax.set_xlim(-19.5, 19.5)
    ax.set_ylim(-20.5, 23.0)
    ax.set_xlabel("수평 무브먼트 (in, ← 글러브쪽 / 팔쪽 →)", fontsize=8.9)
    ax.set_ylabel("유도 수직 무브먼트 iVB (in)", fontsize=8.9)
    ax.grid(True, linestyle="-", alpha=0.55)
    ax.set_title("A. 구종 무브먼트 해부: 포심 데드존과 '2.5cm 커터'의 함정", fontsize=10.5, fontweight="bold", loc="left", pad=22)

    # Panel B: The Arsenal Usage Paradox — MLB Usage% vs Exit Velocity Allowed & Stuff+/Pitching+
    ax = axes[1]
    clean_ax(ax)
    order = ["FF", "SL", "CU", "FS"]
    sub = mlb_ars.set_index("pitch_type").loc[order].reset_index()
    y = np.arange(len(sub))[::-1]
    labels = [
        "포심 (FF)\n94.5 mph",
        "슬라이더/커터 (SL)\n90.5 mph",
        "커브 (CU)\n81.4 mph",
        "스플리터 (FS)\n88.8 mph",
    ]

    # Plot Exit Velocity (horizontal bars from 70 to 105 mph) with usage % badges & Stuff+ callouts!
    ev_vals = sub["avg_ev_mph"].values
    bar_cols = [CRIMSON, CRIMSON, COBALT, TEAL]
    ax.barh(y, ev_vals - 70, left=70, color=bar_cols, height=0.52, alpha=0.88, zorder=3)
    ax.axvline(89.0, color="#64748B", linestyle="--", lw=0.95, alpha=0.55, zorder=1)
    ax.text(89.3, 3.46, "MLB 평균 타구속도 (약 89 mph)", fontsize=7.4, color="#475569", va="bottom", ha="left")

    extra_notes = [
        "98.4 mph | 구사 39.5% · Stuff+ 79.5",
        "102.2 mph | 구사 33.7% · Stuff+ 80.9",
        "87.2 mph | 구사 15.1% · Stuff+ 95.0 · 헛스윙 50%",
        "77.2 mph | 구사 11.6% · Pitching+ 106.6",
    ]
    for yi, ev, col, txt in zip(y, ev_vals, bar_cols, extra_notes):
        ax.text(ev + 0.6, yi, txt, va="center", ha="left", fontsize=7.6, color=col, fontweight="bold",
                bbox=dict(boxstyle="square,pad=0.06", facecolor="#FFFFFF", edgecolor="none", alpha=0.82), zorder=5)

    # Callout box summarizing the 73.3% vs 26.7% paradox
    ax.text(
        71.2,
        -0.55,
        "볼배합 역설: 하위 1–6% 구위(FF+SL)에 73.3% 의존 → 피타구속도 98–102 mph 폭격\n반면 유일하게 통하던 커브·스플리터(CU+FS) 비중은 합계 26.7%에 불과",
        fontsize=7.6,
        color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=0.9),
        va="top",
        ha="left",
    )

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.4, fontweight="bold")
    ax.set_xlim(70, 128)
    ax.set_ylim(-1.15, 3.72)
    ax.set_xticks([75, 80, 85, 90, 95, 100, 105])
    ax.set_xlabel("2026 MLB 구종별 평균 피타구속도 (mph, 낮을수록 우수)", fontsize=8.9)
    ax.xaxis.grid(True, linestyle="-", alpha=0.65)
    ax.set_title("B. MLB 볼배합 역설: 통하는 구종을 안 던지고, 맞는 구종에 73% 의존", fontsize=10.5, fontweight="bold", loc="left", pad=16)

    fig.suptitle("구종 물리학 정밀 해부: KBO 필살기 152km/h 포심·146km/h 커터가 MLB에서는 배팅볼이 된 이유", fontsize=12.4, fontweight="bold", y=0.955, x=0.04, ha="left")
    fig.text(0.04, 0.90, "고우석 2026 MLB 호크아이 86구 · FanGraphs MLB Stuff+/Pitching+ · 2026 MLB Savant 30구단 평균 및 AAA 우완 분포 대조", fontsize=8.8, color="#475569")
    fig.text(0.04, 0.015, "주: 포심 익스텐션 6.28 ft(MLB 불펜 하위 36.7%)·회전수 2,233 rpm(MLB 평균 2,313 rpm)·iVB 14.9 in(하위 41.0%) — 4개 항목 모두 MLB 평균 하회", fontsize=7.8, color="#64748B")
    save_fig(fig, fig_dir / "fig2_pitch_shape_and_mlb_stuff_trap")


def make_fig3(us_p: pd.DataFrame, fig_dir: Path) -> None:
    fig = plt.figure(figsize=(14.6, 6.2))
    gs = fig.add_gridspec(2, 2, width_ratios=[0.95, 1.18], height_ratios=[1.0, 1.0], wspace=0.28, hspace=0.56, top=0.77, bottom=0.11)

    # Panel A (spans left 2 rows): MLB 86-Pitch Strike Zone Autopsy & 100% LHB Extra-Base Massacre
    ax = fig.add_subplot(gs[:, 0])
    clean_ax(ax)
    mlb = us_p[us_p["level"] == "MLB_2026"].copy()

    # Draw strike zone
    sz = patches.Rectangle((-0.83, 1.55), 1.66, 1.90, linewidth=1.6, edgecolor="#0F172A", facecolor="#F8FAFC", zorder=1)
    ax.add_patch(sz)
    # Inner 3x3 dashed grid
    for gx in [-0.277, 0.277]:
        ax.plot([gx, gx], [1.55, 3.45], color="#CBD5E1", lw=0.7, ls="--", zorder=1)
    for gz in [2.183, 2.817]:
        ax.plot([-0.83, 0.83], [gz, gz], color="#CBD5E1", lw=0.7, ls="--", zorder=1)

    non_hits = mlb[~mlb["event"].isin(["Home Run", "Double", "Single"])]
    singles = mlb[mlb["event"] == "Single"]
    xbh = mlb[mlb["event"].isin(["Home Run", "Double"])].reset_index(drop=True)

    ax.scatter(non_hits["plate_x"], non_hits["plate_z"], s=28, color="#94A3B8", alpha=0.45, edgecolors="none", label="일반 투구 (78구)", zorder=2)
    ax.scatter(singles["plate_x"], singles["plate_z"], s=58, color=COBALT, alpha=0.85, edgecolors="#FFFFFF", lw=0.8, label="단타 (3개)", zorder=4)
    ax.scatter(xbh["plate_x"], xbh["plate_z"], s=145, marker="*", color=CRIMSON, edgecolors="#0F172A", lw=0.7, label="장타 (5/5 좌타 · 103–105mph)", zorder=6)

    # Annotate all 5 LHB extra-base rockets cleanly with zero overlap!
    ann_cfg = [
        ("Patrick Bailey", "Home Run", "2026-07-09", "7/9 베일리(좌) HR\nSL 89.0 · 103.1mph", (1.02, 2.02), "left"),
        ("Patrick Bailey", "Home Run", "2026-07-20", "7/20 베일리(좌) HR\nFF iVB 12.6 · 103.6mph", (1.02, 2.75), "left"),
        ("Kyle Manzardo", "Double", "2026-07-20", "7/20 만자도(좌) 2B\nFF iVB 12.1 · 103.4mph", (1.02, 3.45), "left"),
        ("Petey Halpin", "Double", "2026-07-20", "7/20 할핀(좌) 2B\nSL · 105.0mph", (-1.02, 2.72), "right"),
        ("Chase DeLauter", "Double", "2026-07-20", "7/20 딜라우터(좌) 2B\nSL · 105.0mph", (-1.02, 1.85), "right"),
    ]
    for bname, ev, dt, lbl, (tx, ty), ha in ann_cfg:
        row = xbh[(xbh["batter"] == bname) & (xbh["event"] == ev) & (xbh["date"] == dt)]
        if len(row) > 0:
            rx, rz = float(row["plate_x"].iloc[0]), float(row["plate_z"].iloc[0])
            ax.annotate(
                lbl,
                xy=(rx, rz),
                xytext=(tx, ty),
                ha=ha,
                va="center",
                fontsize=7.1,
                color=CRIMSON,
                fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.22", facecolor="#FFFFFF", edgecolor=CRIMSON, alpha=0.92, lw=0.75),
                arrowprops=dict(arrowstyle="-|>", color=CRIMSON, lw=1.0, shrinkA=2, shrinkB=5),
                zorder=8,
            )

    # Platoon split badge at bottom
    ax.text(
        0.0,
        0.52,
        "2026 MLB 좌우 스플릿:  vs 좌타 OPS 1.616 (13타수 6안타 · 2루타 3 · 홈런 2)   |   vs 우타 OPS .730 (장타 0)",
        ha="center",
        va="center",
        fontsize=7.4,
        color="#0F172A",
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#FEF2F2", edgecolor="#FECACA", lw=0.9),
    )

    ax.set_xlim(-2.45, 2.45)
    ax.set_ylim(0.25, 4.15)
    ax.set_xlabel("좌우 로케이션 plate_x (ft, 포수 시점)", fontsize=8.8)
    ax.set_ylabel("높이 plate_z (ft)", fontsize=8.8)
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(-0.03, 1.005), ncol=3, fontsize=7.1, columnspacing=0.6, handletextpad=0.3)
    ax.set_title("A. 2026 MLB 86구 해부: 허용 장타 5개가 100% 좌타자·한복판 FF/SL", fontsize=10.3, fontweight="bold", loc="left", pad=28)

    # Panel B-Top: Spin Rate Pre vs Post Sticky-Stuff Suspension (Myth Busted!)
    ax1 = fig.add_subplot(gs[0, 1])
    clean_ax(ax1)
    us_p = us_p.copy()
    us_p["phase"] = np.where(
        us_p["level"] == "MLB_2026",
        "2_MLB",
        np.where(us_p["team"].str.contains("Toledo"), "1_Toledo", "3_StPaul"),
    )
    phases = ["1_Toledo", "2_MLB", "3_StPaul"]
    px = np.array([0, 1, 2])
    spin_cfg = [
        ("CU", COBALT, "커브 (CU)", 38),
        ("SL", AMBER, "슬라이더 (SL)", 38),
        ("FF", CRIMSON, "포심 (FF)", -45),
    ]
    for pt, col, lbl, off in spin_cfg:
        vals = [float(us_p[(us_p["pitch_type"] == pt) & (us_p["phase"] == ph)]["spin_rpm"].mean()) for ph in phases]
        ax1.plot(px, vals, color=col, lw=2.3, marker="o", markersize=6.0, label=lbl)
        for xi, v in zip(px, vals):
            ax1.text(xi, v + off, f"{v:.0f}", ha="center", va="bottom" if off > 0 else "top", fontsize=7.6, color=col, fontweight="bold")
    ax1.axvline(1.5, color=CRIMSON, linestyle="--", lw=1.1, alpha=0.8)
    ax1.text(1.53, 2750, "7/25 이물질 징계", fontsize=7.5, color=CRIMSON, fontweight="bold", va="top")
    ax1.set_xticks(px)
    ax1.set_xticklabels(["AAA 털리도 (ERA 2.60)", "MLB 미네소타 (9.00)", "AAA 세인트폴 (징계 후 12.54)"], fontsize=7.9)
    ax1.set_xlim(-0.35, 2.35)
    ax1.set_ylim(2030, 2810)
    ax1.set_ylabel("평균 회전수 (rpm)", fontsize=8.6)
    ax1.yaxis.grid(True, linestyle="-", alpha=0.6)
    ax1.legend(frameon=False, loc="lower left", bbox_to_anchor=(0.0, 1.00), ncol=3, fontsize=7.7)
    ax1.set_title("B-1. 이물질 징계 통념 검증: 회전수는 징계 후에도 1rpm도 안 줄었다", fontsize=10.0, fontweight="bold", loc="left", pad=22)

    # Panel B-Bottom: What ACTUALLY Collapsed Post-Suspension (Zone%, CSW%, SL Usage, SL Whiff%)
    ax2 = fig.add_subplot(gs[1, 1])
    clean_ax(ax2)
    metrics_b = [
        ("전체 존 비율\n(Zone%)", [39.5, 44.2, 34.9]),
        ("콜+헛스윙률\n(CSW%)", [27.5, 25.6, 22.6]),
        ("슬라이더 구사율\n(SL%)", [25.2, 33.7, 11.8]),
        ("슬라이더 헛스윙률\n(SL Whiff%)", [30.6, 25.0, 0.0]),
    ]
    bx = np.arange(len(metrics_b))
    w = 0.25
    b_cols = [TEAL, AMBER, CRIMSON]
    b_lbls = ["털리도 (징계 전)", "MLB (4경기)", "세인트폴 (징계 후)"]
    for idx_p in range(3):
        vals = [m[1][idx_p] for m in metrics_b]
        bars = ax2.bar(bx + (idx_p - 1) * w, vals, width=w, color=b_cols[idx_p], alpha=0.90, label=b_lbls[idx_p])
        for bar, v in zip(bars, vals):
            ax2.text(bar.get_x() + bar.get_width() / 2, v + 1.0, f"{v:.1f}%", ha="center", va="bottom", fontsize=7.1, color=b_cols[idx_p], fontweight="bold")
    ax2.set_xticks(bx)
    ax2.set_xticklabels([m[0] for m in metrics_b], fontsize=8.0)
    ax2.set_ylim(0, 54)
    ax2.set_ylabel("비율 (%)", fontsize=8.6)
    ax2.yaxis.grid(True, linestyle="-", alpha=0.6)
    ax2.legend(frameon=False, loc="lower left", bbox_to_anchor=(0.0, 1.00), ncol=3, fontsize=7.6)
    ax2.set_title("B-2. 실제 세인트폴 붕괴 원인: 제구(Zone%)와 슬라이더 자신감 증발", fontsize=10.1, fontweight="bold", loc="left", pad=18)

    fig.suptitle("45일 붕괴의 전말: MLB 좌타자 집중 포화와 7월 25일 이물질 징계 이후의 제구·구종 실종", fontsize=12.4, fontweight="bold", y=0.955, x=0.04, ha="left")
    fig.text(0.04, 0.90, "2026 MLB 4경기(86구) + 2026 AAA 털리도(436구)·세인트폴(212구) 총 734구 공식 호크아이 추적 데이터 전수 대조", fontsize=8.8, color="#475569")
    fig.text(0.04, 0.012, "주: 세인트폴(징계 후) 슬라이더 평균 구속은 MLB 90.5 mph → 87.1 mph로 -3.4 mph 급락하며 25구 동안 헛스윙 0개를 기록, 9.1이닝 11볼넷(BB/9 10.6) 후 8/28 DFA", fontsize=7.7, color="#64748B")
    save_fig(fig, fig_dir / "fig3_mlb_lhb_autopsy_and_suspension_myth")


def make_fig4(kbo_top: pd.DataFrame, fig_dir: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(14.6, 5.7), gridspec_kw={"width_ratios": [1.05, 1.10]})
    fig.subplots_adjust(wspace=0.33, top=0.77, bottom=0.14)

    # Panel A: The 5-Day Upgrade — KBO 2023 vs KBO Sept 2026 (Normalized/Annotated Multi-Metric Panel)
    ax = axes[0]
    clean_ax(ax)
    # Show clean paired horizontal bars of key KBO indicators (% scale + dual clear annotations)
    items = [
        ("포심 구사율 (%)", 57.8, 41.7, "57.8% → 41.7% (다변화)", TEAL),
        ("커터+커브+포크 (%)", 42.1, 58.3, "42.1% → 58.3% (+신규 포크)", TEAL),
        ("헛스윙률 Whiff% (%)", 31.5, 37.0, "31.5% → 37.0% (상위 1.5%)", NAVY),
        ("콜+헛스윙 CSW% (%)", 28.9, 36.0, "28.9% → 36.0% (상위 0.7%)", NAVY),
        ("볼넷률 BB% (%)", 11.5, 6.7, "11.5% → 6.7% (거의 반토막)", TEAL),
    ]
    y = np.arange(len(items))[::-1]
    h = 0.34
    v23 = [it[1] for it in items]
    v26 = [it[2] for it in items]
    ax.barh(y + h / 2, v23, height=h, color=LIGHT_SLATE, label="2023 KBO LG (미국 진출 전 · ERA 3.68)")
    ax.barh(y - h / 2, v26, height=h, color=NAVY, label="2026.09 KBO LG (미국 복귀 직후 · ERA 1.57)")
    for yi, (_, a, b, note, col) in zip(y, items):
        mx = max(a, b)
        ax.text(mx + 1.2, yi, note, va="center", ha="left", fontsize=7.6, color=col, fontweight="bold")

    # Add biomechanical box at bottom of Panel A!
    ax.text(
        1.2,
        -0.78,
        "3D 메커니즘 진화 (y=54.3ft 동일 기준, KBO 중앙값 5.89ft 불변)\n· 릴리스 높이: 5.45→5.04ft (-12.5cm) · VAA: -4.14°→-3.58°\n· 러버 이동(-2.63→-1.48ft)+포크(FO) → KBO 투구+ 105.5→111.8",
        fontsize=7.2,
        color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=0.9),
        va="top",
        ha="left",
    )

    ax.set_yticks(y)
    ax.set_yticklabels([it[0] for it in items], fontsize=8.3, fontweight="bold")
    ax.set_xlim(0, 96)
    ax.set_ylim(-1.72, 4.65)
    ax.set_xticks([0, 20, 40, 60])
    ax.set_xlabel("비율 (%)", fontsize=8.9)
    ax.xaxis.grid(True, linestyle="-", alpha=0.6)
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0.0, 1.00), ncol=1, fontsize=7.8)
    ax.set_title("A. 미국 실패의 역설: 2023년보다 완성된 투수로 돌아온 고우석", fontsize=10.4, fontweight="bold", loc="left", pad=32)

    # Panel B: KBO 2026 High-Velocity Relievers (FF Velocity vs KBO iVB) — Who Avoids the Go Woo-suk Trap?
    ax = axes[1]
    clean_ax(ax)
    # Load self-contained 2026 KBO RPs distribution CSV
    rp26 = pd.read_csv(fig_dir.parent / "data" / "kbo_2026_rp_ff_distribution.csv")

    # Reference medians
    med_v = 144.25
    med_ivb = 19.96
    ax.axvline(med_v, color="#94A3B8", ls="--", lw=0.9, zorder=1)
    ax.axhline(med_ivb, color="#94A3B8", ls="--", lw=0.9, zorder=1)
    # Highlight "MLB Translation Zone" (High Velo >= 149 km/h AND High Carry iVB >= 20.5 in)
    rect = patches.Rectangle((148.5, 20.3), 4.5, 4.2, facecolor="#CCFBF1", edgecolor=TEAL, ls="--", lw=1.0, alpha=0.42, zorder=1)
    ax.add_patch(rect)
    ax.text(148.65, 24.2, "MLB 적합 고수직·강속구 존", fontsize=7.6, color=TEAL, fontweight="bold", va="top")

    ax.scatter(rp26["ff_v50"], rp26["ivb"], s=34, color="#94A3B8", alpha=0.45, edgecolors="none", zorder=2, label="2026 KBO 불펜 (n=120)")

    # Highlight Go Woo-suk + top MLB-archetype KBO young arms
    hl_cfg = [
        ("고우석", CRIMSON, "*", 165, "고우석 (LG)\n151.7 km/h · iVB 17.3\n(구속 2위 · iVB 리그 평균 이하)", (147.8, 16.0), "right"),
        ("김택연", TEAL, "o", 75, "김택연 (두산)\n150.3 · iVB 23.4 · Stuff+ 135", (147.6, 23.4), "right"),
        ("임지민", TEAL, "o", 65, "임지민 (NC)\n150.4 · iVB 21.9", (147.6, 21.9), "right"),
        ("김영우", COBALT, "o", 65, "김영우 (LG)\n149.3 · iVB 21.2", (143.8, 21.3), "right"),
        ("신영우", AMBER, "o", 65, "신영우 (NC · 151.7)", (151.7, 18.7), "center"),
    ]
    for nm, col, mk, sz, lbl, (tx, ty), ha in hl_cfg:
        row = rp26[rp26["name"] == nm]
        if len(row) > 0:
            vx, vy = float(row["ff_v50"].iloc[0]), float(row["ivb"].iloc[0])
            ax.scatter([vx], [vy], s=sz, marker=mk, color=col, edgecolors="#0F172A", lw=0.8, zorder=6)
            if nm == "신영우":
                ax.text(tx, ty, lbl, ha=ha, va="top", fontsize=7.2, color=col, fontweight="bold")
            else:
                ax.annotate(
                    lbl,
                    xy=(vx, vy),
                    xytext=(tx, ty),
                    ha=ha,
                    va="center",
                    fontsize=7.3,
                    color=col,
                    fontweight="bold",
                    bbox=dict(boxstyle="round,pad=0.22", facecolor="#FFFFFF", edgecolor=col, alpha=0.92, lw=0.8),
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=1.0, shrinkA=2, shrinkB=5),
                    zorder=8,
                )

    ax.text(137.4, 20.15, "KBO 포심 iVB 중앙값 (20.0 in)", fontsize=7.2, color="#64748B", va="bottom")
    ax.text(144.4, 14.3, "KBO 불펜 구속 중앙값 (144.3)", fontsize=7.2, color="#64748B", va="bottom")

    ax.set_xlim(137.0, 153.2)
    ax.set_ylim(14.0, 24.7)
    ax.set_xlabel("2026 KBO 포심 중앙 구속 (km/h)", fontsize=8.9)
    ax.set_ylabel("KBO 3D 수직 무브먼트 iVB (in)", fontsize=8.9)
    ax.grid(True, linestyle="-", alpha=0.55)
    ax.set_title("B. KBO→MLB 포스팅의 교훈: '152km/h'가 아니라 'iVB+구속'이 넘는다", fontsize=10.4, fontweight="bold", loc="left", pad=16)

    fig.suptitle("반전 에필로그와 KBO 포스팅 교훈: 미국이 키운 KBO 완전체 고우석, 그리고 다음 도전자의 조건", fontsize=12.4, fontweight="bold", y=0.955, x=0.04, ha="left")
    fig.text(0.04, 0.90, "좌: 고우석 2023 KBO(800구) vs 2026.09 복귀(314구) 3D 진화 | 우: 2026 KBO 불펜 120명 포심 구속 vs 수직 무브먼트 분포", fontsize=8.8, color="#475569")
    fig.text(0.04, 0.015, "주: KBO 3D iVB는 네이버/PTS 9-파라미터 궤적(y=54.3ft→홈플레이트) 기준이며, MLB 호크아이 iVB와 절대 수치가 다르므로 리그 내 상대 위치로 비교", fontsize=7.8, color="#64748B")
    save_fig(fig, fig_dir / "fig4_kbo_evolution_and_mlb_blueprint")


def main() -> None:
    root = Path(__file__).resolve().parent
    data_dir = root / "outputs" / "data"
    fig_dir = root / "outputs" / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    aba = pd.read_csv(data_dir / "go_aba_percentile_cliff.csv")
    cloud = pd.read_csv(data_dir / "aaa_2026_rhp_arsenal_cloud.csv")
    mlb_ars = pd.read_csv(data_dir / "go_2026_mlb_arsenal_audit.csv")
    us_p = pd.read_csv(data_dir / "go_2026_us_hawkeye_pitches.csv")
    kbo_top = pd.read_csv(data_dir / "kbo_2026_top_velocity_rps.csv")
    jdata = json.loads((root / "outputs" / "go_woosuk_forensics_verified.json").read_text(encoding="utf-8"))

    make_fig1(aba, fig_dir)
    make_fig2(cloud, mlb_ars, jdata, fig_dir)
    make_fig3(us_p, fig_dir)
    make_fig4(kbo_top, fig_dir)


if __name__ == "__main__":
    main()
