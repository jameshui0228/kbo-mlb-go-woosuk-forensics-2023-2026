# 미국 ERA 9.00 → 5일 뒤 KBO ERA 1.57: 3D 트래킹과 호크아이로 해부한 고우석 MLB 실패의 진짜 원인

[English README](README.md) · [매거진 전문 (Markdown)](ku_sda_go_woosuk_mlb_forensics.md) · [인쇄용 PDF (3p)](ku_sda_go_woosuk_mlb_forensics.pdf)

> **2023 KBO → 2024–2026 미국 AA·AAA·MLB → 5일 뒤 2026.09 KBO 복귀 A–B–A 자연실험** — 미네소타 MLB 데뷔(ERA 9.00)와 세인트폴 징계 후 붕괴(ERA 12.54) 끝에 8월 28일 DFA된 고우석이, 불과 5일 뒤 LG 트윈스로 돌아와 **23이닝 ERA 1.57 · FIP 2.36 · CSW% 36.0%(KBO 상위 0.7%)**로 폭격한 이유를 KBO 3D 트래킹 1,114구, AAA 스탯캐스트 1,456구, MLB 호크아이 86구, FanGraphs MLB 불펜 293명 비교로 규명했습니다.

![털리도 머드헨스 시절 마운드에서 역투하는 고우석](outputs/media/hero_go_woosuk_16x9.jpg)

---

## 핵심 결론

- **구속 저하가 아니라 '리그 구위 절벽'**: MLB 포심 평균 구속은 `94.5 mph(152.0 km/h)`로 2023 KBO(`151.2 km/h`)보다 빨랐지만, 구속(`48.0%ile`)·익스텐션(`6.28 ft`, `36.7%ile`)·iVB(`14.9 in`, `41.0%ile`)·회전수(`2,233 rpm`) 4박자가 모두 MLB 평균 아래에 걸리며 **MLB 불펜 293명 중 전체 `Stuff+ 82.0`(하위 0.7%) · 포심 `Stuff+ 79.5`(하위 5.8%)**로 추락.
- **'수평 변화 2.5cm 미만' 고속 커터의 배신과 볼배합 역설**: `90.5 mph` 슬라이더/커터는 수평 변화 `-0.97인치`의 어중간한 자이로 커터(`MLB Stuff+ 80.9`, 하위 1.5% · 피타구속도 `102.2 mph`). 정작 통하던 **스플리터(`Pitching+ 106.6 · 피타구속도 77.2 mph`)**와 **커브(`Stuff+ 95.0 · 헛스윙률 50.0%`)** 비중은 합계 26.7%에 그치고 `포심+슬라이더`에 73.3% 의존.
- **좌타자 전멸(`OPS 1.616`)과 이물질 징계(7월 25일) 회전수 통념 반박**: MLB 허용 장타 5개(`103.1–105.0 mph`)는 **100% 좌타자**. 털리도(`ERA 2.60`) vs 세인트폴 징계 후(`ERA 12.54`) 648구 대조 결과 **회전수는 1rpm도 줄지 않았고(`포심 2,183 → 2,181 rpm`, `커브 2,520 → 2,580 rpm`)**, 실제 붕괴 원인은 **존 비율 급락(`39.5% → 34.9%`, 9.1이닝 11볼넷)**과 **슬라이더 구속·헛스윙 증발(`90.5 → 87.1 mph`, 헛스윙 `0.0%`)**.
- **5일 만의 KBO 업그레이드 & 포스팅 교훈**: 미국에서 익힌 **12.5cm 낮아진 릴리스(`5.45 → 5.04 ft`, VAA `-4.14° → -3.58°`)**, **포크볼 장착**, **볼넷률 반토막(`11.5% → 6.7%`)**으로 KBO 상위 0.7%(`CSW% 36.0%`) 완전체 복귀. 차기 포스팅 투수는 단순 구속이 아니라 **김택연(`150.3 km/h · iVB 23.4 in · Stuff+ 135`)** 같은 고수직 무브먼트+좌타 결정구가 필수.

---

## 주요 시각화

1. **[그림 1 — 같은 152km/h의 리그 백분위 절벽 & 4년 ERA 궤적](outputs/figures/fig1_aba_league_cliff.png)**
2. **[그림 2 — 구종 무브먼트 데드존 해부 & MLB 볼배합 역설](outputs/figures/fig2_pitch_shape_and_mlb_stuff_trap.png)**
3. **[그림 3 — MLB 86구 좌타자 장타 로케이션 & 이물질 징계 전후 호크아이 검증](outputs/figures/fig3_mlb_lhb_autopsy_and_suspension_myth.png)**
4. **[그림 4 — 5일 만의 KBO 3D 진화 & 2026 KBO 불펜 포스팅 교훈](outputs/figures/fig4_kbo_evolution_and_mlb_blueprint.png)**

---

## 저장소 구조 및 공개 데이터 사전

`outputs/data/`에 분석에 쓰인 **정제 CSV 14종과 단일 진실 공급원 JSON(`go_woosuk_forensics_verified.json`)**이 포함되어 있어, 외부 원천 데이터 없이도 클론 직후 요약 검증과 차트 4종 재현이 가능합니다.

| 파일 (`outputs/data/`) | 행 수 | 내용 |
| :--- | :---: | :--- |
| `go_aba_percentile_cliff.csv` | 5 | KBO 2023 → MLB 2026 → 5일 뒤 KBO 2026 불펜 백분위 절벽 비교 |
| `go_2026_mlb_arsenal_audit.csv` | 4 | 2026 MLB 86구 구종별 무브먼트·피타구속도·FanGraphs `Stuff+`/`Pitching+` |
| `go_2026_us_hawkeye_pitches.csv` | 734 | 2026 MLB(86구) + AAA 털리도·세인트폴(648구) 호크아이 투구별 원본 |
| `go_2026_us_3phase_hawkeye.csv` | 3 | 2026 미국 3단계(털리도 2.60 → MLB 9.00 → 징계 후 세인트폴 12.54) 요약 |
| `go_2026_aaa_gamelogs.csv` | 28 | 2026 AAA 경기별 투구 일지 (털리도·세인트폴) |
| `go_us_career_splits.csv` | 13 | 2024–2026 미국 마이너(R–AAA)·MLB 구단별 통산 성적 |
| `go_kbo_2023_3d_pitches.csv` / `go_kbo_2026_3d_pitches.csv` | 800 / 314 | 공통 릴리스 평면(`y = 54.3 ft`)으로 정렬한 KBO 2023·2026 3D 투구별 기록 |
| `go_kbo_2023_vs_2026_3d.csv` / `go_kbo_arsenal_2023_2026.csv` | 2 / 9 | KBO 2023 vs 2026년 9월 복귀 3D 메커니즘·구종 배합 대조 |
| `go_kbo_platoon_dedup.csv` | 4 | 타석 단위 중복 제거 완료 KBO 좌우 타자 스플릿 (2023·2026) |
| `aaa_2026_rhp_arsenal_cloud.csv` | 1,270 | 그림 2 배경용 2026 미국 AAA 우완 구종 무브먼트 분포 |
| `kbo_2026_rp_ff_distribution.csv` / `kbo_2026_top_velocity_rps.csv` | 120 / 15 | 그림 4용 2026 KBO 불펜 120명 포심 구속 vs iVB 분포 및 상위 15인 |

### 바로 실행하기 (외부 원천 데이터 불필요)

```bash
pip install -r requirements.txt
python3 portfolio_demo.py              # 핵심 지표 및 검증 요약 출력
python3 generate_go_woosuk_charts.py   # 본문 차트 4종(PNG·SVG) 즉시 재현
```

---

## 출처 및 라이선스

- **KBO 3D 투구 트래킹:** Hugging Face `slothman3878/kbo_playbyplay` (`CC-BY-4.0`)
- **MLB·AAA 투구 트래킹 및 지표:** MLB 공식 Stats API(`statsapi.mlb.com`), Baseball Savant, FanGraphs (비상업적 스포츠 데이터 연구 목적)
- **대표 사진:** Minda Haas Kuhlmann, Wikimedia Commons (`CC BY 4.0`)
- **코드 및 원고 라이선스:** [MIT License](LICENSE)

**작성**: 허창민 (KU-SDA)
