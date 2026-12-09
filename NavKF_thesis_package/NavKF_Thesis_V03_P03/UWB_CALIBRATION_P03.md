# NavKF — Physical Calibration Experiment `P03`, Multi-Point Calibration & LOLO Validation

**Date:** 2026-12-09  
**Dataset Directory:** [logs/uwb/calibration/HORIZONTAL_INSTALLATION_P03/](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P03/horizontal_p03_analysis.json)  
**Immutable Frozen Pre-Fit Record:** [frozen_models_p03_validation.json](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P03/frozen_models_p03_validation.json)  
**Multi-Point & LOLO Artifact:** [multipoint_calibration_analysis.json](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P03/multipoint_calibration_analysis.json)  
**System Status:** `GEOMETRY_PROVISIONAL` · `RANGE_CALIBRATION_PENDING` · `PHASE_CALIBRATION_PENDING` · `INDEPENDENT_VALIDATION_PENDING` (`calibrated: false`)

---

## 1. Confirmed Geometry, Capture Integrity & Stream Quality (`P03`)

The mobile robot (`T1_PHYSICAL`: `0528009071802376 / 2376`) was manually moved to the surveyed third fiducial **`P03 = (1.80, 2.80, 0.08) m`** beneath fixed wall anchors `A1 (0.00, 0.00, 2.22) m` (`HW AncID: 1`) and `A2 (2.00, 0.00, 2.22) m` (`HW AncID: 0`, height difference `dz = -2.14 m`). Direct tape slant ranges were not measured; theoretical reference geometry is derived mathematically from the surveyed Cartesian coordinates (`SURVEYED_CARTESIAN_DERIVED_REF`).

| Anchor | Horiz. Range $r_h$ (m) | Slant Ref $d_3$ (m) | Azimuth ($+\mathrm{Y} \rightarrow +\mathrm{X}$) | Elevation | $\cos\beta$ (`u_x`) | Ideal Ch.5 $\lambda/2$ PDoA (uncal.) |
|---|---:|---:|---:|---:|---:|---:|
| **`A1`** (`AncID:1`) | `3.3286633954` | `3.9572212473` | `+32.73522627°` | `-32.73699178°` | `+0.4548646354` | `+81.87563438°` |
| **`A2`** (`AncID:0`) | `2.8071337695` | `3.5298158592` | `-4.08561678°` | `-37.31984756°` | `-0.0566601794` | `-10.19883230°` |

### Pre-Capture Verification & Concurrent 310 s Capture
- **Pi & Recorder Health:** Prior to `P03`, `field_recorder.py` on `ride_0016` had `384,898` frames (`100.4 Hz`, `0` CRC errors, `0` seq gaps, `0` reconnects/stalls), single owner on `/dev/ttyACM0` (`uwb_receiver.py`), and single TCP client on `10.42.0.50:5003`.
- **Concurrent IMU (`127.0.0.1:5103`):** `31,128` v3 frames over `309.993 s` (`100.415 Hz`), `0` seq gaps, `0` non-`0xFFFFFF` masks (`24/24` IMUs valid), `stm32_t_us dt = 9877..10123 us` (`std = 4.361 us`), STM32 HSI drift **`+4368.069 ppm`** (`rmse = 10.549 ms`), Pico XTAL drift **`-3.963 ppm`** (`rmse = 1.597 ms`).
- **UWB Stream (`127.0.0.1:5106`, `4,262` valid reports, `0` invalid):**
  - **`A1` (`AncID:1`, app id `0`):** `2,443` valid frames over `309.754 s` (**`7.887 Hz`**), `dt_ms`: `med = 89.993`, `p95 = 338.00`, `max = 882.97 ms`, `280` gaps `> 250 ms`, `28` `> 500 ms`. Slant `D`: `mean = 3.8685 m`, **`median = 4.0800 m`** (raw bias **`+0.1228 m`**), `std = 0.4222 m`, `MAD = 0.1700 m`, quantiles `[p05, p25, p75, p95] = [3.02, 3.59, 4.16, 4.35] m`, outliers `25.05% (>3*MAD)`, `39.91% (>30 cm)`. Circular PDoA: **`+116.983°` (`cstd = 17.278°`, `cmed = +118.0°`, `MAD = 8.0°`, `rbar = 0.9555`, `+35.107°` vs ideal `+81.88°`)**. Local XY repeatability `R50 / R95 = 0.1221 / 0.2548 m` (lag-1 ACF: `D = +0.0158`, `PDoA = -0.0036`, `Xcm = +0.9538`).
  - **`A2` (`AncID:0`, app id `1`):** `1,819` valid frames over `309.920 s` (**`5.869 Hz`**), `dt_ms`: `med = 123.91`, `p95 = 482.01`, `max = 1400.98 ms`, `391` gaps `> 250 ms`, `78` `> 500 ms`, `2` `> 1000 ms`. Slant `D`: `mean = 3.7721 m`, **`median = 3.7900 m`** (raw bias **`+0.2602 m`**), `std = 0.1329 m`, `MAD = 0.0400 m`, quantiles `[3.619, 3.760, 3.830, 3.880] m`, outliers `6.98% (>3*MAD)`, `4.34% (>30 cm)`. Circular PDoA: **`-7.510°` (`cstd = 16.620°`, `cmed = -4.0°`, `MAD = 10.0°`, `rbar = 0.9588`, `+2.689°` vs ideal `-10.20°`)**. Local XY repeatability `R50 / R95 = 0.0510 / 0.1300 m` (lag-1 ACF: `D = +0.0070`, `PDoA = +0.0001`, `Xcm = +0.9150`).
  - **Transport vs RF Loss Distinction:** Report counter `R` had `0` gaps (`10` and `7` uint8 wraps) and `uwb_status` reported `+0` `tag_seq_gaps`/`usb_seq_gaps`/`rx_drops`. However, relative to the `~40 Hz` (`~25 ms`) hardware TX superframe verified at `P02`, true RF cycle availability at `P03` dropped to **`19.72%` (`A1`, `~9,947` missed slots)** and **`14.67%` (`A2`, `~10,578` missed slots)**. Note: `p20`-based estimator in [uwb_calibration_p02.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/uwb_calibration_p02.py) returns `30.78% / 29.94%` at `P03` because >80% of intervals spanned multiple cycles (`nominal_superframe_ms` inflated to `39.0 / 51.0 ms`), confirming `40 Hz` nominal baseline must be used when rates fall below `20 Hz`.
  - **Cross-Anchor Residual Correlation:** Across `1,692` pairs (`<= 250 ms`, signed median skew `-73.86 ms`, abs median `134.97 ms`), `distance_residual_pearson_r = -0.0001` and `pdoa_residual_pearson_r = +0.0006` (across `689` tight `<= 25 ms` pairs: `-0.0872` / `+0.0617`).

---

## 2. Mandatory Frozen-Model Evaluation at `P03` (Before Any Refit)

Saved immutably to [frozen_models_p03_validation.json](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/calibration/HORIZONTAL_INSTALLATION_P03/frozen_models_p03_validation.json):

| Model & Source | `A1` Pred Raw / Obs (`res`) | `A2` Pred Raw / Obs (`res`) | `A1` Pred PDoA / Err | `A2` Pred PDoA / Err | `P03` `Method C Rob` / `D Rob` / `E KF` RMSE (m) |
|---|---|---|---|---|---|
| **Raw Unfitted (`R0`)** | `3.9572` / `4.0800` (`+0.1228 m`) | `3.5298` / `3.7900` (`+0.2602 m`) | `—` | `—` | **`0.6511`** (`74.9%`) / `—` / `—` |
| **Model A: Frozen `P01`** (`+0.210`, `+0.280 m`; `-27.532°`, `+175.364°`) | `4.1672` / `4.0800` (`-0.0872 m`) | `3.8098` / `3.7900` **`(-0.0198 m)`** | `+54.34°` / `+62.64°` | `+165.17°` / **`-172.68°`** | **`0.5352`** (`74.9%`) / `2.1383` (`71.2%`) / **`0.3447`** (`74.9%`) |
| **Model B: Frozen 2-Pt Const** (`+0.2801`, `+0.2814 m`) | `4.2373` / `4.0800` (`-0.1573 m`) | `3.8112` / `3.7900` **`(-0.0212 m)`** | `—` | `—` | `0.5980` (`74.9%`) / `—` / `—` |
| **Model B: Frozen 2-Pt `0-DoF` Affine** (`a1=0.8524, a2=0.9978`) | `4.3813` / `4.0800` **`(-0.2569 m corr err, RMSE 0.5663 m)`** | `3.8116` / `3.7900` (`-0.0216 m`) | `—` | `—` | `0.7343` (`78.9%`) *(worse than raw)* / `—` / `—` |
| **Model B: Frozen 2-Pt `phase_fit`** (`A1: s=-1, 0.60, -73.43°`; `A2: REJECTED`) | `—` | `—` | `+24.30°` / **`+92.68°`** | **`REJECTED (INSUFF_GEOM)`** | `Method B A1 = 3.3604 m` / `D REJECTED` |
| **Model B: Saved 2-Pt AvgDiag** (`+8.761°`, `+94.337°`) | `—` | `—` | `+90.64°` / `+26.35°` | `+84.14°` / `-91.65°` | `—` / `0.6469` (`74.9%`) / `—` |

- **Key Frozen Validation Takeaway:** `A2`'s `+0.28 m` constant range bias generalized within **`2.0 cm`** at `P03` (`P01=+0.2800`, `P02=+0.2828`, `P03=+0.2602 m`), whereas Model B's `0-DoF` 2-point affine fit on `A1` (`scale=0.852438`) overfit `P01->P02` and degraded `P03` range error to `-25.7 cm` (`RMSE = 0.5663 m`). Likewise, `A1`'s 2-point `phase_fit` inverted polarity to `s = -1` and failed by `+92.68°` (`3.360 m` single-anchor RMSE).

---

## 3. Three-Point Range Calibration (`R0`, `R1`, `R2`) & Uncertainty Budget

Using location medians (`M = 3` physical positions, equal location weight `1/3`, plus `MAD^-2` and $N_{\mathrm{eff}}^{-1}$ sensitivity checks):

| Anchor | Model | Fitted Parameters (Equal Location Weight) | Uncertainty (`±SE`) | Location RMSE (m) | Residuals `[P01, P02, P03]` (m) | Verdict |
|---|---|---|---|---:|---|---|
| **`A1`** | `R0: d_raw` | `—` | `—` | `0.2462` | `[+0.2100, +0.3502, +0.1228]` | Baseline |
| **`A1`** | **`R1: d_raw - b`** | **`b = +0.2277 m`** *(med `+0.2100 m`; `w_Neff = +0.3318 m`)* | **`±0.0662 m`** *(vs `1.3–9.5 mm` $N_{\mathrm{eff}}$ SE)* | **`0.0937`** | `[-0.0177, +0.1225, -0.1049]` | **Preferred (`2 DoF`)** |
| **`A1`** | `R2: a*d_raw + b` | `a = 1.005568`, `b = -0.2479 m` | `±0.18664`, `±0.6840 m` | `0.0936` | `[-0.0216, +0.1239, -0.1024]` | **Rejected (overfit, 1 DoF)** |
| **`A2`** | `R0: d_raw` | `—` | `—` | `0.2745` | `[+0.2800, +0.2828, +0.2602]` | Baseline |
| **`A2`** | **`R1: d_raw - b`** | **`b = +0.2743 m`** *(med `+0.2800 m`; `w_Neff = +0.2721 m`)* | **`±0.0071 m`** *(vs `2.7–14.9 mm` $N_{\mathrm{eff}}$ SE)* | **`0.0101`** | `[+0.0057, +0.0085, -0.0141]` | **Preferred (`2 DoF`)** |
| **`A2`** | `R2: a*d_raw + b` | `a = 1.001125`, `b = -0.2784 m` | `±0.01878`, `±0.0695 m` | `0.0100` | `[+0.0049, +0.0091, -0.0140]` | **Rejected (no gain over R1)** |

- **Temporal Autocorrelation & Sample Size ($M = 3 \ll N$):** Positive-sum Geyer $\tau_{\mathrm{int}}$ reaches **`18.79`** on `A2 @ P02` (`11,986` frames $\rightarrow N_{\mathrm{eff}} = 637.7$, frame SE `3.44 -> 14.91 mm`), while between-location systematic multipath on `A1` gives location SE **`66.2 mm`** (`9.4 cm` loc RMSE) — confirming why `M = 3` physical positions cannot be treated as independent frame samples and why `R2` (`a ≈ 1.00`) is rejected.

---

## 4. Multi-Point PDoA Forensics & `~180°` `A2` Phase Anomaly Investigation

Testing $\phi_{\mathrm{pred}} = \mathrm{wrap}(s \cdot K \cdot \cos\beta + \phi_0)$ across `{P01, P02, P03}` (`cos_b` span `= 0.398` on both anchors along `Y = 2.80 m`) revealed a sharp physical split between the **`Y = 2.80 m` operating plane (`P02`, `P03`)** and steep-elevation **`P01` (`el = -51.9° / -53.3°`)**:

1. **Along `Y = 2.80 m` (`P02 + P03`), Both Anchors Share Identical Polarity & Effective Aperture:**
   - **`A1` (`el = -37.3° .. -32.7°`):** **`s = +1`**, **`K = 155.0°`** ($d_{\mathrm{eff}} = 1.99\;\mathrm{cm} = 0.861\,\lambda/2$), **`phi0 = +46.47°`** (`RMSE = 0.00°`; nominal `K=180°` gives `RMSE = 4.97°`, `phi0 = +40.08°`).
   - **`A2` (`el = -32.7° .. -37.3°`):** **`s = +1`**, **`K = 153.5°`** ($d_{\mathrm{eff}} = 1.97\;\mathrm{cm} = 0.853\,\lambda/2$), **`phi0 = +1.17°`** (`RMSE = 0.00°`; nominal `K=180°` gives `RMSE = 5.31°`, `phi0 = +8.00°`).
2. **Root-Cause Evidence for `A2` `P01` `+112.49°` vs `P02` `-68.57°` (`164.9°` Jump):**
   - **NOT ordinary $360^\circ$ wrapping:** $360^\circ$ wrapping leaves $+112.49^\circ$ and $-68.57^\circ$ $\approx 181^\circ$ apart; and at `P01`'s $\cos\beta = -0.3493$, the `Y=2.80 m` model predicts **`-52.4°`**, which is **`+164.9°` (~half-cycle / `180°` branch flip)** away from observed `+112.49°`. Shifting ONLY `A2 @ P01` by `180°` (`+112.49 -> -67.51°`) puts ALL THREE points onto **`K = +164.5°, phi0 = -0.7°` with `6.9°` RMSE** (`res = [-9.4°, +6.9°, +2.5°]`).
   - **Verified inside BU04 RF hardware & range-inliers:** `P01` is stable across both halves (`h1 = +112.4°, h2 = +112.5°, 98.7% > 0°`), produces the same `+112.56°` PDoA on clean range inliers (`6,220` frames) vs outliers (`+112.16°`), AND drove BU04's own `SDK_az` to `+44.43°` (`local_x = +2.02 m`) — ruling out range-outlier bursts, parser wrapping bugs, and 3D board tilt (`±45°` board tilt cannot reduce 3-pt raw RMSE below `51.3°` on `A2`). Because `P01` sits near the wall at steep elevation (`-51.9° / -53.3°`, `A1` also shifted `-64.2°`), the evidence points to **off-boresight antenna E-plane pattern phase reversal / sidelobe / grazing wall-reflection half-cycle branch flip at `< -45°` elevation** — to be verified directly by `P05`/`P06`.
   - **Decision:** Do **NOT** force a `3-point` unrestricted PDoA calibration (`3-pt raw RMSE = 28.1° A1, 76.9° A2`) and keep `calibrated: false` pending `P04/P05/P06`.

---

## 5. Leave-One-Location-Out (LOLO) Cross-Validation

| Fold (`Held Out`) | Train | `A1 R1` / `R2` Med Err (m) | `A2 R1` / `R2` Med Err (m) | Phase Identifiability (`A1` / `A2`) | LOLO `R1` `Method C Rob` / `E KF` RMSE (m) |
|---|---|---|---|---|---|
| **Fold 1 (`P01`)** | `P02, P03` | **`-0.0265`** / `-1.2203` | **`+0.0085`** / `+0.0620` | Both `cos_b` OK (`0.398`) -> Err `-64.2°` / `+164.9°` (`Method D = 1.553 m`) | **`0.4384`** (`69.7%`) / **`0.1826`** |
| **Fold 2 (`P02`)** | `P01, P03` | **`+0.1838`** / `+0.2123` | **`+0.0127`** / `+0.0332` | `A1 UNIDENT` (`0.062 < 0.15`); `A2 Err = +173.5°` | **`0.3782`** (`63.9%`) / **`0.3277`** |
| **Fold 3 (`P03`)** | `P01, P02` | **`-0.1573`** / `-0.2569` | **`-0.0212`** / `-0.0216` | `A1 Err = +81.6°`; `A2 UNIDENT` (`0.106 < 0.15`) | **`0.5980`** (`74.9%`) / **`0.4413`** |

Across ALL THREE folds, `R1` beats `R2` (`0-DoF` affine hits `-1.220 m` error on `P01`!), proving `R1` constant-bias correction is strictly safer across `P01–P03`.

---

## 6. `P03` Estimator Comparison & Pairing-Skew Tolerance Sweep

Defined **$R_{95}$**: 95th percentile of sorted 2D Euclidean error $\|\hat{\mathbf{p}}_i - \mathbf{p}_{\mathrm{ref}}\|_2$ across valid fixes. Tightening pairing tolerance proves why `250 ms` cannot be assumed for moving robots: in greedy FIFO matching, `250 ms` locks onto multi-superframe lag (`P02 med_skew = 174.0 ms`; `P03 = 135.0 ms` at `5.46 Hz`), whereas **`25 ms`** re-aligns `P02` to `0.15 ms` (`99.7%`, `38.48 Hz`) while `P03` yields `689` pairs (`2.22 Hz`, `37.9%` of min anchor) and `10 ms` yields `348` (`1.12 Hz`).

| Estimator Variant at `P03 (1.80, 2.80 m)` | Sample Status | Valid Fixes (%) | Rate (Hz) | Bias Norm (m) | MAE (m) | RMSE (m) | $R_{95}$ Err (m) | Rep $R_{50}/R_{95}$ (m) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `Method C: Raw` (`250ms`) | Unfitted | `1,692 (100.0%)` | `5.46` | `0.219` | `0.8185` | `1.0689` | `2.2395` | `0.402 / 1.976` |
| `Method C: Raw Robust` (`250ms`) | Unfitted | `1,268 (74.9%)` | `4.09` | `0.341` | `0.5061` | `0.6511` | `1.2227` | `0.264 / 0.858` |
| `Method C: Frozen P01 Robust` | Frozen Model A | `1,267 (74.9%)` | `4.09` | `0.262` | `0.4079` | `0.5352` | `1.1230` | `0.242 / 0.840` |
| `Method E: UWB KF (Frozen P01)` | Frozen Model A | `1,267 (74.9%)` | `4.09` | `0.276` | `0.2998` | `0.3447` | `0.6550` | `0.148 / 0.391` |
| `Method C: 3-Pt R1 Robust` (`250ms`) | 3-Pt In-Sample R1 | `1,267 (74.9%)` | `4.09` | `0.281` | `0.4227` | `0.5528` | `1.1646` | `0.251 / 0.867` |
| `Method C: 3-Pt R1 Robust` (`50ms` / `25ms`) | Tight Skew | `769 (73.2%)` / `500 (72.6%)` | `2.49 / 1.61` | `0.298 / 0.292` | `0.436 / 0.449` | `0.571 / 0.605` | `1.172 / 1.171` | `—` |
| `Method E: UWB KF (3-Pt R1)` | 3-Pt In-Sample R1 | `1,267 (74.9%)` | `4.09` | `0.300` | `0.3204` | `0.3730` | `0.6974` | `0.162 / 0.425` |
| `Method D: 3-Pt R1 + Y2.80 Rob WLS` | **In-Sample Y=2.80** | `1,267 (74.9%)` | `4.09` | **`0.068`** | **`0.2407`** | **`0.3122`** | **`0.5729`** | `0.181 / 0.562` |

*(No UWB measurements are injected into `NavESKF` / `nav_eskf.py`.)*

---

## 7. Recommended Next Physical Reference Points (`P04+`)

Do **not** mark calibration final or collect Dataset B/C before resolving the geometry/phase questions above:
1. **`P04 = (1.00, 2.80, 0.08) m` (IMMEDIATE NEXT PRIORITY):** Centered point along `Y = 2.80 m` between `P02` and `P03` ($\cos\beta = \pm 0.2730$, $\mathrm{az} = \pm 19.65^\circ$, $\mathrm{el} = -35.74^\circ$, derived $d_3 = 3.6633\;\mathrm{m}$ each). Directly verifies whether both `A1` (`+88.78°` predicted) and `A2` (`-40.73°` predicted) follow the linear $K \approx 154^\circ$ curve, checks `A1` bias monotonicity, and measures center-room RF rate.
2. **`P05 = (0.35, 1.50, 0.08) m`:** Closer to `A1` (`el_A1 = -53.8°`) to test whether `P01`-like PDoA shift tracks steep downward elevation.
3. **`P06 = (1.65, 1.50, 0.08) m`:** Symmetric close point near `A2` (`el_A2 = -53.8°`) to test whether `A2`'s `~180°` branch flip reproduces near `< -45°` elevation.
4. **Reserved Independent Hold-Out Validation (Dataset B — never used in fitting):** `V01_HOLD = (0.60, 2.20, 0.08) m` and `V02_HOLD = (1.40, 3.40, 0.08) m` (+ additional grid/dynamic Dataset C trajectories).
