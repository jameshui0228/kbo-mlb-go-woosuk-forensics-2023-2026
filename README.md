# MLB ERA 9.00 → KBO ERA 1.57 Five Days Later: A 3D Tracking & Hawk-Eye Autopsy of Woo-Suk Go's MLB Stint

[한국어 README (Korean)](README.ko.md) · [Magazine Article (Korean Markdown)](ku_sda_go_woosuk_mlb_forensics.md) · [Print PDF (3 pages)](ku_sda_go_woosuk_mlb_forensics.pdf)

> **Cross-League A–B–A Natural Experiment (2023 KBO → 2024–2026 US MiLB/MLB → Sept 2026 KBO Return)** — Five days after electing free agency following a Minnesota Twins DFA (`9.00` MLB ERA, `12.54` post-suspension St. Paul AAA ERA), Woo-Suk Go returned to the LG Twins and immediately dominated KBO (`23.0 IP, 1.57 ERA, 2.36 FIP, 36.0% CSW% — 99.3rd percentile`). Combining **1,114 KBO 3D tracked pitches (against 882,837 league pitches)**, **1,456 AAA Statcast pitches**, **86 MLB Hawk-Eye pitches**, and **FanGraphs MLB/KBO Stuff+ benchmarks**, this study isolates the exact biomechanical and pitch-shape mechanisms behind his MLB failure and immediate KBO dominance.

![Woo-Suk Go pitching for Toledo Mud Hens](outputs/media/hero_go_woosuk_16x9.jpg)

---

## Key Findings

1. **Not a Velocity Collapse — A Brutal League-Baseline Cliff (`KBO 98.3%ile → MLB 0.7%ile Stuff+`)**:
   - Contrary to popular belief, Go's MLB 4-seam fastball (`94.5 mph / 152.0 km/h`) was actually faster than his 2023 KBO median (`151.2 km/h`), and he dominated Detroit's upper minors in the 2026 first half (`AA Erie 0.66 ERA, 22K/2BB`; `AAA Toledo 2.60 ERA, 0.98 WHIP, 0 HR`).
   - Yet in MLB, all four fastball pillars sat below the MLB reliever median (`94.5 mph` = `48.0%ile`, `6.28 ft` extension = `36.7%ile`, `14.9 in` iVB = `41.0%ile`, `2,233 rpm` vs MLB avg `2,313 rpm`). Result: **FanGraphs MLB `Stuff+ 82.0` (`0.7%ile` of 293 relievers)** and **`FF Stuff+ 79.5` (`5.8%ile`, `98.4 mph` avg exit velo allowed)** — while `Location+` (`93.9`, `33.8%ile`) was playable.
2. **The `< 1-Inch` Cutter/Slider Trap & Pitch-Mix Paradox**:
   - His signature KBO `90.5 mph` hard cutter/slider measured **`-0.97 in` horizontal break** (`< 2.5 cm`) with `+4.86 in` vertical rise — grading **`MLB SL Stuff+ 80.9` (`1.5%ile`)** and getting crushed at **`102.2 mph` avg exit velocity**.
   - Paradoxically, his two effective MLB-grade pitches — **Curveball (`CU`, `Stuff+ 95.0`, `50.0%` whiff)** and US-developed **Splitter (`FS`, `Location+ 128.8`, `Pitching+ 106.6`, `77.2 mph` avg EV)** — totaled just **26.7% usage**, while he leaned **73.3%** on his bottom-decile `FF + SL`.
3. **100% Left-Handed Extra-Base Massacre & Sticky-Stuff Spin Myth Busted**:
   - All **5 extra-base hits allowed in MLB (2 HR, 3 2B; all `103.1–105.0 mph` EV)** came against **left-handed batters (`vs LHB OPS 1.616` vs `vs RHB OPS .730`)**, culminating in a 4-XBH July 20 outing vs. Cleveland.
   - Comparing **436 Toledo pitches (pre-suspension, `2.60 ERA`) vs. 212 St. Paul pitches (post-July 25 glove-substance suspension, `12.54 ERA`)** disproves the spin-drop narrative: **spin rate fell by 0 rpm** (`FF 2,183 → 2,181`, `CU 2,520 → 2,580`, `SL 2,313 → 2,389`). The real collapse was command (`Zone% 39.5% → 34.9%`, `11 BB in 9.1 IP`) and slider abandonment (`33.7% → 11.8%` usage, `90.5 → 87.1 mph`, **`0.0%` whiff on 25 pitches**).
4. **The 5-Day KBO Upgrade & Posting Blueprint**:
   - Aligned to a common `y = 54.3 ft` release plane (where the KBO league median stayed `5.89 ft` in both 2023 and 2026), Go returned to LG with a **12.5 cm lower release (`5.45 → 5.04 ft`)**, flatter **VAA (`-4.14° → -3.58°`)**, reduced fastball reliance (`57.8% → 41.7%`), a new **forkball (`FO`)**, and cut his walk rate nearly in half (`11.5% → 6.7%`), leaping to **`KBO Pitching+ 111.8` (`94.8%ile`)** and **`CSW% 36.0%` (`99.3%ile`)**.
   - Lesson for future KBO-to-MLB relievers: Go's KBO fastball had elite velocity (`151.7 km/h`) but below-median KBO carry (`17.3 in` vs `20.0 in` median); high-carry KBO flame-throwers such as **Kim Taek-yeon (`150.3 km/h`, `23.4 in`, `Stuff+ 135`)** project far cleaner MLB fastball translation.

---

## Visualizations

| Figure | Description |
| :--- | :--- |
| ![A-B-A League Cliff](outputs/figures/fig1_aba_league_cliff.png) | **Fig 1. A–B–A League Percentile Cliff & 4-Year ERA Trajectory** — KBO 2023 (`98%ile`) → MLB 2026 (`0.7%ile`) → KBO Sept 2026 (`99.3%ile CSW%`). |
| ![Pitch Shape & MLB Trap](outputs/figures/fig2_pitch_shape_and_mlb_stuff_trap.png) | **Fig 2. Movement Map & MLB Pitch-Mix Paradox** — Dead-zone FF & `<1 in` HB slider (`73.3%` usage, `98–102 mph` EV) vs underused CU/FS (`26.7%`). |
| ![LHB Autopsy & Suspension Myth](outputs/figures/fig3_mlb_lhb_autopsy_and_suspension_myth.png) | **Fig 3. MLB 86-Pitch LHB Autopsy & Post-Suspension Spin Test** — 5/5 XBH to LHB + zero spin drop after July 25 vs Zone%/slider collapse. |
| ![KBO Evolution & Posting Blueprint](outputs/figures/fig4_kbo_evolution_and_mlb_blueprint.png) | **Fig 4. KBO 2023 vs Sept 2026 Upgrade & KBO→MLB Blueprint** — `-12.5 cm` release/VAA upgrade + 2026 KBO reliever velocity vs iVB map. |

---

## Repository Structure & Data Dictionary

```text
├── compute_go_woosuk_forensics.py         # Full KBO 3D + MLB/AAA Hawk-Eye & benchmark pipeline (CLI)
├── generate_go_woosuk_charts.py           # Standalone Matplotlib 4-figure generator (300 DPI PNG + SVG)
├── portfolio_demo.py                      # Zero-external-data verification CLI summary
├── ku_sda_go_woosuk_mlb_forensics.md      # Editorial feature article (Korean Markdown)
├── ku_sda_go_woosuk_mlb_forensics.html    # Web & print-ready editorial HTML
├── ku_sda_go_woosuk_mlb_forensics.pdf     # 3-page headerless print magazine PDF
├── requirements.txt                       # Python dependencies
├── LICENSE                                # MIT License (code & prose)
└── outputs/
    ├── go_woosuk_forensics_verified.json  # Single-source-of-truth verified metrics JSON
    ├── data/                              # 14 exported UTF-8-SIG analysis CSVs (see table below)
    ├── figures/                           # 4 publication figures (PNG 300 DPI + SVG)
    └── media/                             # 16:9 CC BY 4.0 hero photograph
```

| File (`outputs/data/`) | Rows | Description |
| :--- | :---: | :--- |
| `go_aba_percentile_cliff.csv` | 5 | A–B–A league percentile comparison (`KBO 2023 → MLB 2026 → KBO Sept 2026`) |
| `go_2026_mlb_arsenal_audit.csv` | 4 | MLB 2026 86-pitch breakdown (`FF/SL/CU/FS` movement, EV, FanGraphs `Stuff+`/`Pitching+`) |
| `go_2026_us_hawkeye_pitches.csv` | 734 | Pitch-by-pitch 2026 MLB (86) + AAA Toledo/St. Paul (648) Hawk-Eye tracking |
| `go_2026_us_3phase_hawkeye.csv` | 3 | 3-phase summary (`Toledo ERA 2.60 → MLB ERA 9.00 → Post-Suspension St. Paul ERA 12.54`) |
| `go_2026_aaa_gamelogs.csv` | 28 | Official 2026 Triple-A game-by-game pitching logs (`Toledo` & `St. Paul`) |
| `go_us_career_splits.csv` | 13 | Complete 2024–2026 US minor/major league team-level splits (`R` through `MLB`) |
| `go_kbo_2023_3d_pitches.csv` | 800 | Go Woo-suk 2023 KBO 3D pitches aligned to common release plane (`y = 54.3 ft`) |
| `go_kbo_2026_3d_pitches.csv` | 314 | Go Woo-suk Sept 2026 KBO return 3D pitches aligned to `y = 54.3 ft` |
| `go_kbo_2023_vs_2026_3d.csv` | 2 | Pre-US vs post-US KBO 3D biomechanical & pitch-mix comparison |
| `go_kbo_arsenal_2023_2026.csv` | 9 | Pitch-type 3D summary across KBO 2023 and Sept 2026 |
| `go_kbo_platoon_dedup.csv` | 4 | Deduplicated PA-level KBO LHB vs RHB platoon splits (2023 & 2026) |
| `aaa_2026_rhp_arsenal_cloud.csv` | 1,270 | 2026 AAA RHP pitch-movement cloud (`FF/SL/FC/CU/FS`, `>=80` pitches) for Fig 2 |
| `kbo_2026_rp_ff_distribution.csv` | 120 | 2026 KBO reliever fastball velocity vs 3D iVB distribution for Fig 4 |
| `kbo_2026_top_velocity_rps.csv` | 15 | Top 15 KBO 2026 velocity relievers for MLB translation benchmarking |

---

## Quickstart & Reproducibility

### 1. Instant Verification & Chart Regeneration (No External Raw Files Required)

```bash
pip install -r requirements.txt
python3 portfolio_demo.py
python3 generate_go_woosuk_charts.py
```

### 2. Full Raw-Data Pipeline Reproduction

Raw league-wide Parquet files (`882,837` KBO pitches) and external Savant/FanGraphs scans are excluded from Git tracking. Supply local paths via CLI flags (MLB/AAA game logs and pitch tracking are fetched live from the official MLB Stats API):

```bash
python3 compute_go_woosuk_forensics.py \
  --kbo-pbp-dir /path/to/hf_kbo_pbp \
  --kbo-stuff-csv /path/to/kbo_stuff_location_pitching_plus_2023_2026.csv \
  --mlb-dir /path/to/mlb_league_scan \
  --out-dir outputs
```

---

## Data Sources, Attribution & License

- **KBO 3D Pitch Tracking (2023–2026):** `slothman3878/kbo_playbyplay` on Hugging Face (`CC-BY-4.0`).
- **MLB & Triple-A Pitch Tracking / Game Logs:** Official MLB Stats API (`statsapi.mlb.com`), Baseball Savant, and FanGraphs (`Stuff+`/`Location+`/`Pitching+`), analyzed strictly for non-commercial sports analytics research.
- **Hero Photograph:** Minda Haas Kuhlmann, *Woo-Suk Go pitching for the Toledo Mud Hens at Werner Park* (July 12, 2025), Wikimedia Commons (`CC BY 4.0`).
- **Code & Editorial License:** Released under the [MIT License](LICENSE).

**Author**: Changmin Heo (`허창민`, KU-SDA)
