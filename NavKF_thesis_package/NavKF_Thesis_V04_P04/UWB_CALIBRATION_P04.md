# NavKF — Physical Calibration Experiment P04, Frozen-Model Validation & 4-Point Analysis

**Timestamp:** 2026-12-09 UTC (`HORIZONTAL_INSTALLATION_P04`)  
**Dataset Directory:** [logs/uwb/calibration/HORIZONTAL_INSTALLATION_P04](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P04)  
**Key Artifacts:**
- Immutable pre-fit frozen validation: [frozen_models_p04_validation.json](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P04/frozen_models_p04_validation.json) ([tools/uwb_frozen_eval_p04.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/uwb_frozen_eval_p04.py))
- Consolidated `P04` analysis: [horizontal_p04_analysis.json](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P04/horizontal_p04_analysis.json)
- 4-point calibration & LOLO validation: [multipoint_calibration_p04.json](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P04/multipoint_calibration_p04.json) ([tools/uwb_calibration_p04.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/uwb_calibration_p04.py))
- Figures (`10` PNG + `10` vector PDF): [plots/](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P04/plots) ([tools/uwb_p04_plots.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/uwb_p04_plots.py))
- LaTeX Thesis Chapter Fragment: [docs/thesis/UWB_CALIBRATION_P04.tex](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/docs/thesis/UWB_CALIBRATION_P04.tex)

---

## 1. Reference Geometry & Provenance

Fixed horizontal wall anchors remain unchanged from `P01`–`P03` (separation `2.00 m`, height `2.22 m`):
- **`A1_PHYSICAL` (`AncID:1`, app `anchor_id:0`):** `(0.00, 0.00, 2.22) m`
- **`A2_PHYSICAL` (`AncID:0`, app `anchor_id:1`):** `(2.00, 0.00, 2.22) m`
- **Mobile Tag `T1_PHYSICAL`:** `0528009071802376 / 2376`, nominal height `z = 0.08 m` (`Δz = -2.14 m`)

**Provenance Classification:** `DISPLACEMENT_DERIVED_REF_FROM_P03` (NOT independently Cartesian-surveyed, and NO direct tape slant ranges were measured at `P04`). `P04 = (1.00, 2.80, 0.08) m` is derived from a manually measured `-0.80 m` translation along `-X` from surveyed `P03 = (1.80, 2.80, 0.08) m`, holding `Y = 2.80 m` and `z = 0.08 m` constant, carrying manual translation uncertainty relative to surveyed `P03`.

Because `P04` lies exactly on the `X = 1.00 m` room midline, geometric ranges and elevations are identical on both anchors:

| Quantity | Anchor `A1` `(0.00, 0.00, 2.22)` | Anchor `A2` `(2.00, 0.00, 2.22)` |
|---|---:|---:|
| Horizontal range $r_h$ | `2.9732137495 m` | `2.9732137495 m` |
| 3D slant range $d_{\mathrm{ref}}$ | `3.6632772213 m` | `3.6632772213 m` |
| Azimuth $\mathrm{az}$ (`+Y` to `+X`) | `+19.65382406°` | `-19.65382406°` |
| Elevation $\mathrm{el}$ | `-35.74482582°` | `-35.74482582°` |
| Direction cosine $u_x = \cos\beta$ | `+0.2729796135` | `-0.2729796135` |
| Ideal $\lambda/2$ PDoA ($K=180^{\circ}, \phi_0=0$) | `+49.13633043°` | `-49.13633043°` |

![P04 Physical Geometry](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P04/plots/p04_01_physical_geometry.png)

---

## 2. Capture Integrity & Concurrent IMU / Clock Audit

Pre-capture health verified all five Raspberry Pi services `active`, hardened IMU recorder `ride_0016` running cleanly (`582,852` frames prior to capture with `0` CRC errors, `0` seq gaps, `0` stalls), exclusive USB CDC ownership by `navkf-uwb-receiver` (PID `1235` on `/dev/ttyACM0`), and both Tee interfaces (`127.0.0.1:5103` IMU, `127.0.0.1:5106` UWB) live.

Simultaneous stationary capture (`310 s`, captured `2026-12-09T15:12:28Z`–`15:17:43Z`) yielded:
- **UWB (`uwb_raw.jsonl`):** `12,735` valid frames (`A1`: `430`, `A2`: `12,305`), `0` invalid frames, `0` `tag_seq_gaps`, `0` `usb_seq_gaps`, `0` serial `rx_drops`, `0` report-counter `R` gaps (`2` wraps on `A1`, `48` wraps on `A2`).
- **IMU (`imu_raw.jsonl`):** `31,132` v3 frames over `309.989 s` (`100.429 Hz`), **`0` CRC errors**, **`0` sequence gaps**, `0` non-`24/24` masks (`sensor_mask = 0xffffff` on every frame), `dt = 9.879–10.121 ms` (`std = 4.238 µs` on STM32 timer).
- **Clock Sync vs. Pi Monotonic:** `stm32_vs_pi`: `31,132` samples, `+4266.391 ppm`, `6.1437 ms` RMSE (consistent with uncalibrated STM32 HSI); `pico_vs_pi`: `12,735` samples, `-4.224 ppm`, `0.7782 ms` RMSE.
- **Aligned Pairs:** `12,729` pairs (`aligned_pairs.jsonl`); IMU/INS separation preserved (`tools/nav_eskf.py` untouched).

---

## 3. Mandatory Pre-Fit Frozen-Model Out-of-Sample Validation

Before fitting any parameter on `P04`, the exact frozen coefficients saved from `P03` ([multipoint_calibration_analysis.json](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P03/multipoint_calibration_analysis.json)) were evaluated unchanged on `P04` and preserved in [frozen_models_p04_validation.json](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P04/frozen_models_p04_validation.json).

### 3.1 Frozen Range Evaluation

| Anchor | Raw Median (m) | Raw Bias vs. Ref (m) | Frozen 3-Pt `R1` Pred (m) | Frozen 3-Pt `R1` Residual (m) | Raw / 3-Pt `R1` Frame MAE (m) | Raw / 3-Pt `R1` Frame RMSE (m) | Frozen `P01` Bias Residual (m) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`A1`** (`b = +0.2277 m`) | `3.8550` | `+0.1917` | `3.8909772213` | **`-0.0360`** | `0.2709` → `0.2037` | `0.3212` → `0.3104` | `-0.0183` |
| **`A2`** (`b = +0.2743 m`) | `4.0000` | `+0.3367` | `3.9375772213` | **`+0.0624`** | `0.3406` → **`0.0875`** | `0.3469` → **`0.1451`** | `+0.0567` |

### 3.2 Frozen `Y = 2.80 m` (`P02/P03`) Phase Generalization & Rounding Audit

`P04` is the first unseen intermediate location inside `Y = 2.80 m` testing the frozen `P02/P03` phase model without refitting. Comparing prompt 2-decimal rounded `φ₀` (`+46.47°`, `+1.17°`) against exact 3-decimal saved JSON `φ₀` (`+46.475°`, `+1.221°`) yields trivial rounding differences of `+0.0050°` (`A1`) and `+0.0510°` (`A2`):

| Anchor | Observed PDoA `cmean` (`cstd`) | Ideal `λ/2` Pred (Residual) | Prompt Frozen `Y=2.80` Pred (Residual) | Exact JSON Frozen `Y=2.80` Pred (Residual) | Frozen MAE / RMSE (`°`) | Within `±15°` / `±30°` |
|---|---:|---:|---:|---:|---:|---:|
| **`A1`** | `+91.5588°` (`7.6526°`) | `+49.1363°` (`+42.422°`) | `+88.78184°` (**`+2.777°`**) | `+88.78684°` (`+2.772°`) | `6.625` / **`8.139`** | **`93.72%`** / **`100.0%`** |
| **`A2`** | `-43.6214°` (`13.3399°`) | `-49.1363°` (`+5.515°`) | `-40.73237°` (**`-2.889°`**) | `-40.68137°` (`-2.940°`) | `11.558` / **`13.623`** | **`68.23%`** / **`99.15%`** |

Sub-3-degree out-of-sample circular mean errors confirm that the frozen `P02/P03` planar phase model (`s = +1`, `K ≈ 154°`) generalizes quantitatively across the `Y = 2.80 m` region!

![Frozen Phase vs Measured](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P04/plots/p04_05_frozen_phase_vs_measured.png)
![Circular Phase Residuals](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P04/plots/p04_06_circular_phase_residuals.png)

---

## 4. Asymmetric RF Availability Investigation Across `P01`–`P04`

Although `P04 = (1.00, 2.80, 0.08) m` is geometrically equidistant (`3.6633 m`, `|el| = 35.74°`, `|cos β| = 0.2730`) from `A1` and `A2`, the two anchors exhibited extreme RF asymmetry with **zero** transport/UART losses:

| Experiment | `A1` Rate (`Hz`) | `A1` Yield vs `40 Hz` | `A1` Max Gap (`ms`) | `A2` Rate (`Hz`) | `A2` Yield vs `40 Hz` | `A2` Max Gap (`ms`) |
|---|---:|---:|---:|---:|---:|---:|
| Vertical `900 s` | `8.851` | — | `1048.03` | `33.729` | — | `122.01` |
| `P01` `(1.067, 1.296)` | `24.630` | `61.58%` | `300.98` | `24.375` | `60.94%` | `300.99` |
| `P02` `(0.20, 2.80)` | `38.614` | `96.54%` | `361.00` | `38.667` | `96.67%` | `361.00` |
| `P03` `(1.80, 2.80)` | `7.887` | `19.72%` | `882.97` | `5.869` | `14.67%` | `1400.98` |
| **`P04` `(1.00, 2.80)`** | **`1.388`** | **`3.47%`** | **`4535.88`** | **`39.695`** | **`99.24%`** | **`49.98`** |

- **`A1 @ P04`:** `430` valid reports in `309.823 s`; median `dt = 489.03 ms`, `p95 = 2140.56 ms`, `max = 4535.88 ms`, `365` gaps `>100 ms`, `308` gaps `>250 ms`, `213 >500 ms`, `107 >1000 ms`; range `med = 3.8550 m`, `std = 0.2946 m`, `MAD = 0.0750 m` (`33.26% > 3×MAD` outliers), local `X/Y` rep `R50 = 0.0539 m / R95 = 0.1304 m`, temporal lag-1 autocorr `r = +0.0793` (dist) / `-0.0310` (PDoA), uniform stability across `60 s` sub-windows (`0.93–2.24 Hz`, `med_d = 3.765–3.860 m`, `cmean = 90.16–94.21°`).
- **`A2 @ P04`:** `12,305` valid reports in `309.987 s`; median `dt = 25.002 ms`, `p95 = 25.999 ms`, `max = 49.979 ms`, `0` gaps `>100 ms`; range `med = 4.0000 m`, `std = 0.1384 m`, `MAD = 0.0400 m` (`5.36% > 3×MAD` outliers), local `X/Y` rep `R50 = 0.0632 m / R95 = 0.2816 m`, temporal lag-1 autocorr `r = +0.0111` (dist) / `+0.0165` (PDoA), sub-window rates `39.63–39.77 Hz`.
- **Cross-Anchor Residual Correlation (`250 ms` greedy pairs):** `r_distance = -0.0764`, `r_pdoa = +0.0305` (uncorrelated, contradicting shared Tag TX failure). Because `T1` sustained `39.695 Hz` (`99.24%` of `40 Hz`) into `A2` simultaneously with `0` Pico UART/USB drops on `A1`, `A1`'s `1.388 Hz` rate stems from `P04`-specific asymmetric anchor RF reception loss / fading at `A1` (hardware/multipath/antenna orientation difference) rather than Tag stoppage or serial drops; no speculative single physical root cause is assigned beyond verified link asymmetry.

![Rates Across P01-P04](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P04/plots/p04_02_measurement_rates_all.png)
![Time Series](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P04/plots/p04_03_range_phase_timeseries.png)
![Range Residuals](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P04/plots/p04_04_range_residuals.png)

---

## 5. Positioning Comparison & Pairing-Skew Sensitivity at `P04`

### 5.1 Estimator Benchmarks (`250 ms` pairing unless single-anchor)

| Estimator | Validation Class | Valid Fixes (`%` att.) | Rate (`Hz`) | MAE (`m`) | RMSE (`m`) | `R50` Err (`m`) | `R95` Err (`m`) | Bias `|mean|` (`m`) | Rep `R50 / R95` (`m`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Method C Raw` | Unfitted | `430` (`100%`) | `1.385` | `0.6848` | `0.8003` | `0.5087` | `1.4939` | `0.4136` | `0.2321 / 1.6486` |
| `Method C Raw Robust` | Unfitted | `288` (`66.98%`) | `0.928` | `0.4614` | `0.4741` | `0.4471` | `0.6712` | `0.4205` | `0.1269 / 0.4965` |
| `Method C Frozen P01` / `Rob` | Frozen `P01` | `99.77%` / `66.98%` | `1.38` / `0.93` | `0.472` / `0.195` | `0.6712` / `0.2394` | `0.262` / `0.167` | `1.482` / `0.456` | `0.226` / `0.121` | `0.1223 / 0.4671` (rob) |
| `Method C Frozen 3-Pt R1` | Frozen `3-Pt R1` | `429` (`99.77%`) | `1.382` | `0.4930` | `0.6884` | `0.2857` | `1.4516` | `0.2691` | `0.2200 / 1.5263` |
| `Method C Frozen 3-Pt R1 Rob` | Frozen `3-Pt R1` | `288` (`66.98%`) | `0.928` | `0.2186` | `0.2627` | `0.1928` | `0.4981` | `0.1620` | `0.1216 / 0.4669` |
| `Method E UWB KF (3-Pt R1)` | Frozen `3-Pt R1` | `288` (`66.98%`) | `0.928` | `0.1954` | `0.2295` | `0.1761` | `0.4160` | `0.1610` | `0.1017 / 0.3210` |
| **`Method B A1` (`Y=2.80`)** | **Frozen Out-of-Sample** | `430` (`100%`) | `1.385` | `0.3569` | **`0.4629`** | `0.2843` | `0.9616` | `0.1682` | `0.2762 / 0.8781` |
| **`Method B A2` (`Y=2.80`)** | **Frozen Out-of-Sample** | `12,305` (**`100%`**) | **`39.692`** | `0.3407` | **`0.4020`** | `0.2988` | `0.7008` | `0.0838` | `0.2819 / 0.7358` |
| `Method D WLS Ungated` | Frozen `3-Pt+Y2.80` | `430` (`100%`) | `1.385` | `0.2378` | `0.3047` | `0.1760` | `0.6574` | `0.0707` | `0.1644 / 0.6281` |
| **`Method D Robust WLS`** | **Frozen `3-Pt+Y2.80`** | `288` (`66.98%`) | `0.928` | **`0.1355`** | **`0.1547`** | **`0.1241`** | **`0.2642`** | **`0.0562`** | `0.1144 / 0.2565` |
| **`Method E KF over WLS`** | **Frozen `3-Pt+Y2.80`** | `288` (`66.98%`) | `0.928` | **`0.1111`** | **`0.1297`** | **`0.1011`** | **`0.2284`** | **`0.0551`** | `0.0818 / 0.2115` |
| `Method C 4-Pt R1 Rob` | 4-Pt In-Sample | `288` (`66.98%`) | `0.928` | `0.2063` | `0.2528` | `0.1818` | `0.4523` | `0.1558` | `0.1190 / 0.4596` |
| `Method D 4-Pt Rob WLS` | 4-Pt In-Sample | `288` (`66.98%`) | `0.928` | `0.1309` | `0.1503` | `0.1186` | `0.2582` | `0.0428` | `0.1142 / 0.2562` |

Because `A2` streamed cleanly at `39.69 Hz`, single-anchor frozen `Method B (A2)` bridged `A1`'s `1.39 Hz` dropouts with **`0.4020 m` RMSE (`0.3407 m` MAE, `100%` of `12,305` epochs)**!

### 5.2 Pairing-Skew Sensitivity (`10, 25, 50, 100, 250 ms`)

| Max Skew | Pairs (`% min`) | Med `|Skew|` (`ms`) | `P95` `|Skew|` (`ms`) | `Method C Rob` (`valid / RMSE m`) | `Method D Rob WLS` (`valid / RMSE m`) | `Method E KF` (`valid / RMSE m`) |
|---|---:|---:|---:|---:|---:|---:|
| `250 ms` | `430` (`100.0%`) | `226.099` | `240.628` | `288 / 0.2627` | `288 / 0.1547` | `288 / 0.2295` |
| `100 ms` | `430` (`100.0%`) | `75.150` | `90.021` | `287 / 0.2680` | `287 / 0.1548` | `287 / 0.2273` |
| `50 ms` | `430` (`100.0%`) | `25.111` | `49.944` | `286 / 0.2649` | `286 / 0.1595` | `286 / 0.2186` |
| **`25 ms`** | `430` (`100.0%`) | **`0.096`** | `24.953` | `237 / 0.2846` | `237 / 0.1620` | `237 / 0.2451` |
| **`10 ms`** | `306` (`71.16%`) | **`0.059`** | `0.150` | `116 / 0.3403` | `116 / 0.1842` | `116 / 0.2997` |

Chronological FIFO pairing with `250 ms` tolerance locked onto `~226.1 ms` stale `A2` frames (`~9` cycles old), whereas `25 ms` maintains `100%` pair yield (`430/430`) while snapping median UART skew to `96 µs` (`0.096 ms`). Note that tight UART arrival skew reflects USB/UART delivery cadence (~`60–96 µs`), **not** proof of synchronized sub-ms RF ranging epochs.

![Position Scatter](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P04/plots/p04_07_position_scatter.png)
![RMSE vs Availability](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P04/plots/p04_08_rmse_vs_availability.png)
![Pairing Skew](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P04/plots/p04_09_pairing_skew_sensitivity.png)

---

## 6. Four-Point Range Calibration, `Y = 2.80 m` Phase Fit, and LOLO Validation

### 6.1 `P01–P04` Range (`R1` Additive vs. `R2` Affine)

- **`A1` (equal loc weight, `M=4`):**
  - `R1`: `b = +0.2187 ± 0.0477 m` (median `+0.2009 m`), loc RMSE `0.0826 m`, residuals `[-0.0087, +0.1315, -0.0959, -0.0269] m`.
  - `R2`: `a = 1.0129 ± 0.1309`, `b = -0.2664 ± 0.4859 m`, loc RMSE `0.0824 m` (`0.2 mm` improvement over `R1`, statistically indistinguishable from `a = 1`).
- **`A2` (equal loc weight, `M=4`):**
  - `R1`: `b = +0.2899 ± 0.0164 m` (median `+0.2814 m`), loc RMSE `0.0284 m`, residuals `[-0.0099, -0.0071, -0.0297, +0.0468] m`.
  - `R2`: `a = 0.9842 ± 0.0398`, `b = -0.2306 ± 0.1502 m`, loc RMSE `0.0273 m`.

Equal location weighting remains mandatory because uneven frame counts (`430` vs. `12,305`) and autocorrelation inflate site bias if weighted by raw `N` or naive `MAD`.

### 6.2 `Y = 2.80 m` Phase Calibration & Persistent `P01` Steep-Elevation Anomaly

- **`P02–P04` (`Y = 2.80 m`, `el = -32.7°` to `-37.3°`, `Δcos β = 0.3982`):**
  - **`A1`:** `s = +1`, `K = 155.5 ± 8.02°` (`d_eff = 1.995 cm = 0.864 × λ/2`), `φ₀ = +47.268 ± 2.47°`, loc RMSE **`1.305°`** (`P02: -0.83°`, `P03: -1.02°`, `P04: +1.84°`; fixed `K = 180°` worsens to `4.209°`).
  - **`A2`:** `s = +1`, `K = 154.0 ± 8.52°` (`d_eff = 1.976 cm = 0.856 × λ/2`), `φ₀ = +0.372 ± 2.62°`, loc RMSE **`1.386°`** (`P02: +1.11°`, `P03: +0.84°`, `P04: -1.95°`; fixed `K = 180°` worsens to `4.491°`).
- **`P01` Steep-Elevation Anomaly Remains Unexplained:** Against the 3-point `Y = 2.80 m` fits, `P01` (`el = -51.88° / -53.27°`) departs by **`-65.19°` (`A1`)** (`+43.10°` vs `+108.29°`) and **`+165.91°` (`A2`, `~180°` branch flip)** (`+112.49°` vs `-53.42°`). Including raw `P01` into 4-point fits collapses to `26.22°` (`A1`) / `73.00°` (`A2`) RMSE with `boundary_hit = true` (`s = -1, K = 60°`). Shifting `P01 A2` by `+180°` aligns all 4 `A2` points (`s=+1, K=164.5±29.16°, φ₀=-0.17°, RMSE=6.021°`), confirming `A2`'s half-cycle jump while `A1` still fails `P01 + 180°` (`46.50°` RMSE).

### 6.3 Leave-One-Location-Out (LOLO) Validation

- **4-Fold Range LOLO (`P01–P04`):** `R1` held-out median errors stay bounded: `Hold P01` (`A1 -0.0116 / A2 -0.0132 m`), `Hold P02` (`+0.1754 / -0.0095 m`), `Hold P03` (`-0.1278 / -0.0396 m`), `Hold P04` (`-0.0360 / +0.0624 m`), giving `Method C Rob / KF` RMSEs of `0.433 / 0.175 m`, `0.391 / 0.342 m`, `0.555 / 0.379 m`, and `0.263 / 0.230 m`. Conversely, `R2` affine explodes to **`-0.6418 m` median error (`0.9792 m` frame RMSE)** on `Hold P01` (`A1`).
- **3-Fold `Y = 2.80 m` Phase & WLS LOLO (`P02–P04`):** Every fold achieves tight out-of-sample phase prediction (`Hold P02`: `A1 -6.00°, A2 +5.44°, Method D WLS 0.2618 m`; `Hold P03`: `A1 -5.15°, A2 +6.49°, Method D WLS 0.3320 m`; `Hold P04`: `A1 +2.77°, A2 -2.94°, Method D WLS 0.1563 m`).

![LOLO Cross-Validation](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P04/plots/p04_10_lolo_cross_validation.png)

---

## 7. Calibration Status & Next Experiment Recommendation

- **Global Status:** **`calibration_finalized = false`** (`GEOMETRY_PROVISIONAL`, `RANGE_CALIBRATION_PENDING`, `PHASE_CALIBRATION_PENDING`, `INDEPENDENT_VALIDATION_PENDING`). Dashboard remains strictly uncalibrated (`calibrated: false`, `apply_provisional_range_bias: false`).
- **Reserved Hold-Out Points:** `V01_HOLD = (0.60, 2.20, 0.08) m` and `V02_HOLD = (1.40, 3.40, 0.08) m` remain completely untouched.
- **Immediate Next Recommended Experiment (`P05`):**
  - Target coordinates: **`P05 = (0.35, 1.50, 0.08) m`** (followed later by `P06 = (1.65, 1.50, 0.08) m`).
  - Geometry: `d1_ref = 2.6367 m` (`el1 = -54.26°`), `d2_ref = 3.0906 m` (`el2 = -43.82°`). Designed specifically to probe steep elevation (`< -45°`) near `A1` and localize the `P01` PDoA anomaly before finalizing Dataset A. **Do not begin `P05` until the robot is physically moved.**
