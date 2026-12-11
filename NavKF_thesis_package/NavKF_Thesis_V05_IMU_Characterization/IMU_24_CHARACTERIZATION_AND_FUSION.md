# NavKF Multi-IMU Research Phase — UWB Reliability, Pico Wi-Fi Hardening, 24-IMU Characterization, and Fusion Scaling

**Date:** `2026-12-09`
**Status:** Offline & Hardware-Recorded Analysis Complete (UWB Calibration **Paused & `UNCALIBRATED`** after `P04`; production [nav_eskf.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/nav_eskf.py) **Unmodified**; Pico W / STM32 **Not Reflashed**)

---

## 1. Phase 1 — UWB RF Reliability Forensics & Region-Guarded Adaptive Localizer

Forensic replay of `Audit_Vert_900s` ([audit15_uwb.jsonl](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/20261209-audit/audit15_uwb.jsonl)) and `P01–P04` ([uwb_reliability_audit.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/uwb_reliability_audit.py), [uwb_reliability_audit.json](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/reliability/uwb_reliability_audit.json)) established:
- **Zero Transport Losses:** Pico UART0/UART1/PIO and USB CDC recorded zero framing, overrun, drop, or `tag_seq_gaps` across all locations (`O=0`, `V=0xc000` in 100% of frames; `dev_dT - pico_dt` remained within `[-1.036, +1.103] ms` across 4.5 s RF gaps on `P04`, proving the `A1` MCU stayed powered and synchronized).
- **Bimodal `25 ms` TDMA Slot Interference:** Co-timed `0 ms` (`|skew| <= 2.5 ms`) A1–A2 pairs exhibit **3×–10× larger range standard deviation** than **`±12.95 ms` half-superframe** pairs (`P01 A1: 0.324 m vs 0.052 m`; `P02 A1/A2: 0.182/0.430 m vs 0.055/0.059 m`; `P04 A1/A2: 0.345/0.291 m vs 0.034/0.127 m`). Setting `max_sync_skew_s = 0.030` preserves both TDMA slots while blocking `174–226 ms` multi-superframe staleness.
- **Region-Guarded Adaptive UWB Localizer ([tools/uwb_adaptive.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/uwb_adaptive.py), verified offline via [test_uwb_adaptive.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/test_uwb_adaptive.py) — 3/3 unit tests pass):** Automatically arbitrates `DUAL_JOINT_WLS` -> `SINGLE_ANCHOR_PHASE` (permitted **only** inside validated `Y = 2.80 m` slice `ValidatedPhaseRegion(min_y_m=2.20, max_y_m=3.50, min_elevation_deg=-42.0, max_abs_cos_b=0.60)`) -> `DUAL_RANGE_BILAT` (outside validated phase regions such as `P01`) -> `PREDICTION_ONLY` (independent constant-velocity KF) -> `STALE`/`AMBIGUOUS`/`INVALID`/`UNCALIBRATED`.

| Location | Naive Unchecked WLS RMSE | Adaptive + KF Valid RMSE | Valid Event Rate | Adaptive Valid $R_{95}$ | Dominant Adaptive Fallback |
|---|---|---|---|---|---|
| `P01` `(1.067, 1.296)` *(outside phase zone)* | `1.3413 m` | **`0.1722 m`** | `24.888 Hz` (`99.98%` w/ pred) | `0.2924 m` | Refuses phase (`DUAL_RANGE_BILAT` `7,712` + `PRED` `7,471`) |
| `P02` `(0.20, 2.80)` | `0.5032 m` | **`0.1301 m`** | `71.655 Hz` (`100.0%` w/ pred) | `0.1685 m` | `DUAL_JOINT_WLS` (`19,340`) + `SINGLE_ANCHOR_PHASE` (`2,084`) |
| `P03` `(1.80, 2.80)` | `0.5615 m` | **`0.1942 m`** | `12.397 Hz` (`100.0%` w/ pred) | `0.3426 m` | `SINGLE_ANCHOR_PHASE` (`3,116`) + `DUAL_JOINT_WLS` (`679`) |
| `P04` `(1.00, 2.80)` *(A1 `1.39 Hz`)* | `0.4028 m` | **`0.1030 m`** | `39.911 Hz` (`100.0%` w/ pred) | `0.1825 m` | `SINGLE_ANCHOR_PHASE A2` (`11,718`) + `DUAL_JOINT_WLS` (`650`) |

Evidence figure: [uwb_reliability_slots_and_adaptive.png](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/uwb/reliability/uwb_reliability_slots_and_adaptive.png).

---

## 2. Phase 2 — Pico W Wi-Fi Gateway Hardening (Offline Verified, Not Flashed)

Hardened [uwb_wifi_gateway.c](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/pico/uwb_bridge/src/uwb_wifi_gateway.c), [lwipopts.h](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/pico/uwb_bridge/config/lwipopts.h), and [tools/uwb_receiver.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/uwb_receiver.py) without reflashing Pico hardware (`navkf_pico_uwb_diag` remains active on Pico W):
- **Pico W Firmware (`navkf_pico_uwb_wifi` v1.0.1 / Protocol v2):** Added bounded `NET_RING_SIZE = 8192`, `crc16_ccitt()`, monotonic `net_seq`, `pico_tx_us`, `PING [token]` RTT echo, `tcp_nagle_disable()`, `SOF_KEEPALIVE`, `5 s` wedged-client teardown (`net_stalls`), `2–15 s` exponential Wi-Fi reconnect backoff + `15 s` stuck-join reset, and `USB_TX_GRACE_US = 50000` decoupling so a closed/stalled USB reader never blocks TCP telemetry.
- **Offline Build Verified:** `navkf_pico_uwb_wifi.elf` (`387,440 B` text, `74,096 B` bss, SHA-256 `7a007b8c6b026b6c6f1f1aefaf50debca27aa77c6096e5ccd3c6a30eb71d14f7`; `.uf2` SHA-256 `0361726f2d96d3c35117c05c1ffa1611199d248a213100cbe33b163f01c22602`).
- **Host Receiver Hardening & Mock TCP Tests ([tools/test_uwb_wifi_gateway.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/test_uwb_wifi_gateway.py)):** Fixed silent FIN `b""` bug in `_run_tcp()`, added `--tcp-idle-timeout` (`5.0 s`), `TCP_NODELAY`/`SO_KEEPALIVE`, exponential backoff (`1..8 s`), `net_seq` gap tracking, `crc16` checking, and `PING` RTT telemetry in `uwb_status.json`. Verified offline against a mock gateway server (clean EOF recovery, `0.5 s` half-open stall detection/reconnect, CRC error detection, `net_seq` gap counting, and RTT computation: `2/2` tests pass).

---

## 3. Phase 3 — Complete 24-IMU Characterization ([tools/imu_characterize.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/imu_characterize.py))

### 3.1 Verified Multi-Hour Raw Hardware Datasets ([imu_fast_loader.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/imu_fast_loader.py))
Every `.bin` recording passed 100% vectorized CRC-16/CCITT-FALSE, sequence continuity, and `0xffffff` (24/24) mask verification, plus explicit 1-second block stationarity checks (`max gyro std <= 0.12 dps`, `max accel std <= 0.05 m/s^2`):

| Dataset | Format & Scale | Frames | Duration | CRC / Gaps / 24-Valid | Stationarity Audit |
|---|---|---|---|---|---|
| `ride_0011` *(primary)* | `v3 (478 B)`, `flags=8`, `±16 g / ±1000 dps`, `800 -> 100 Hz` | `2,286,620` | `22,866.19 s` (`6.352 h`) | `0` / `0` / `100%` | **`0` non-stationary blocks**; `0.17–6.00 h` isothermal (`29.52–29.96 °C`, steady gradient `27.16–31.69 °C`) |
| `ride_0013` *(thermal)* | `v3 (478 B)`, `flags=8`, `±16 g / ±1000 dps`, `800 -> 100 Hz` | `1,811,303` | `18,113.02 s` (`5.031 h`) | `0` / `0` / `100%` | `55` motion blocks (`t >= 7769 s`); initial **`0–776,400` (`2.157 h`) clean stationary cold warm-up (`19.31 -> 32.14 °C`, `+12.83 °C`)** |
| `ride_0008` *(x-check)* | `v3 (478 B)`, `flags=8`, `±16 g / ±1000 dps`, `800 -> 100 Hz` | `901,625` | `9,016.24 s` (`2.505 h`) | `0` / `0` / `100%` | `18` motion blocks (`4783–4791 s`, `7173–7196 s`); initial `1.327 h` clean stationary |
| `rest.bin` *(FS comp)* | `v2 (418 B)`, `flags=20`, `±4 g / ±500 dps`, `800 -> 100 Hz` | `6,023` | `60.22 s` | `0` / `0` / `100%` | `s = 6..60 s` clean stationary comparison baseline |

*TIM2 Clock Precision:* `ride_0011` MCU polling interval `dt_us` `[p1, p50, p99] = [9985, 10000, 10015] us` (`±15 us`).

### 3.2 Complete 24-IMU Allan Deviation, PSD, Correlation & Thermal Summary
- **Overlapping Allan Deviation (`ride_0011`, `tau = 0.01..4573 s`, [imu_02_per_sensor_adev_bi_arw.png](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/imu_research/plots/imu_02_per_sensor_adev_bi_arw.png)):**
  - **Gyroscope ARW (`[0.06, 0.80] s` `-1/2` fit):** `[min, median, max] = [0.2506, 0.2821, 0.5036] deg/sqrt(h)` across 24 IMUs (consistent with `0.007 dps/rtHz` datasheet floor `≈ 0.297 deg/sqrt(h)`). Notice a distinct bimodal group where `U47, U49, U51, U58, U65, U66` exhibit `0.446–0.504 deg/sqrt(h)` while the remaining 18 chips cluster tightly around `0.251–0.290 deg/sqrt(h)`.
  - **Gyroscope Bias Instability (`min / 0.664`):** `[4.289, 7.330, 14.844] deg/h`. Isothermal differential subtraction (`chip - mean`) reaches `4.447 deg/h` on `Gz` (matching settled single-chip `4.486 deg/h`).
  - **Accelerometer VRW Equivalent:** `[87.62, 99.37, 158.92] ug/sqrt(Hz)` (`70 ug/rtHz` datasheet elevated by `100 Hz` polling aliasing, `47.86 Hz` mechanical fan/bench resonance, and chip outliers).
  - **Accelerometer Bias Instability:** `[0.0425, 0.0556, 0.2270] mg`. **`U47 (R1C3)`** shows `0.2270 mg` mean BI (`0.5441 mg` on Z) with a distinct Lorentzian RTS hump (`~0.9 mg` around `tau ≈ 30 s`), while **`U61 (R5C1)` (`|a| = 14.8405 m/s^2`, `a_std_z = 0.0600 m/s^2`)** and **`U52 (R2C4)` (`|a| = 12.1674 m/s^2`)** independently confirm real-hardware static offset outliers matching `nav_sim` modeling.
- **Welch PSD & Full-Scale Quantization (`±16 g / ±1000 dps` vs `rest.bin ±4 g / ±500 dps`, [imu_03_psd_vibration.png](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/imu_research/plots/imu_03_psd_vibration.png)):**
  - Flat plateau (`2–12 Hz`): Accel **`88.63 ug/rtHz`**, Gyro **`5.888 mdps/rtHz`**. A common-mode vertical vibration peak appears at **`47.864 Hz` (`220.23 ug/rtHz`)**.
  - Sample 100 Hz std ratios (`ride_0011` `16g` vs `rest.bin` `4g`): Accel `0.009495` vs `0.009258 m/s^2` (`1.026×`), Gyro `0.04649` vs `0.04807 dps` (`0.967×`) — demonstrating that thermal/DLPF/bench noise dominates single-LSB quantization noise (`0.001382 m/s^2` at `±16 g` vs `0.000346 m/s^2` at `±4 g`) during static rest, whereas dynamic slow-glide sensitivity still favors `±4 g / ±500 dps` (`nav_sim`).
- **24×24 Inter-Sensor Correlation Structure (`2.10M` isothermal samples, [imu_04_corr_matrix_24x24.png](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/imu_research/plots/imu_04_corr_matrix_24x24.png)):**
  - **Broadband (`> 0.5 Hz`):** Nearly independent across chips (`ax: +0.00074`, `ay: +0.00022`, `gx: -0.00167`, `gy: +0.00185`, `gz: +0.00045` mean off-diagonal correlation; `PCA1 = 4.20–5.73%` vs isotropic `4.17%`). Only `az` shows uniform mechanical vertical correlation **`offdiag_mean = +0.01139`** (`same_bus = 0.01139`, `cross_bus = 0.01139` — zero electrical SPI crosstalk).
  - **Slow Drift (`10 s` block average over 6.35 h):** **`ax` (`+0.9911`, `PCA1 = 99.16%`)** and **`ay` (`+0.9794`, `PCA1 = 98.06%`)** correlate almost identically across all 24 chips due to sub-0.05° physical desk/floor thermal tilt over hours, whereas `gz` forms a signed checkerboard (`offdiag = -0.019`, `offdiag_max = +0.976`, `p95 = +0.865`, `PCA1 = 62.3%`) because chips have opposite-signed thermal bias slopes responding to shared room temperature fluctuations!
- **Cold-Start Temperature Dependence (`ride_0013` `19.31 -> 32.14 °C`, [imu_05_temp_dependence.png](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/imu_research/plots/imu_05_temp_dependence.png)):**
  - Median `|d(bias)/dT|`: Gyro `[57.63, 50.78, 43.86] (deg/h)/°C` (cross-checked independently on `ride_0008`: `[35.57, 49.09, 40.82] (deg/h)/°C`); Accel `[0.858, 0.038, 0.516] mg/°C`. Accel Z thermal slopes are uniformly negative (`-0.28` to `-3.40 mg/°C`), whereas Gyro Z slopes span `-96.9` to `+148.9 (deg/h)/°C`, explaining partial common-mode cancellation when averaging gyros.
- **Stationary Ranking & Static-vs-Dynamic Warning ([imu_06_best_worst_ranking.png](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/imu_research/plots/imu_06_best_worst_ranking.png)):**
  - **Best 3 stationary (`comp_score`):** `R3C2/U54` (`rank 1`), `R2C2/U50` (`rank 2`), `R4C4/U60` (`rank 3`).
  - **Worst 3 stationary:** `R1C3/U47` (`rank 24`, RTS accel), `R1C1/U45` (`rank 23`), `R6C1/U65` (`rank 22`).
  - **Critical Caveat:** `U50` ranks `#2` in stationary noise yet exhibits **`1.052°`** uncalibrated gravity misalignment (array median **`0.451°`**, max **`1.931°`**), and in 120 s open-loop `ride_0011` replay `U54` (`#1` static) drifted **`331.44 m`** vs `124.33 m` on `U61`. Stationary noise rank MUST NOT be conflated with dynamic navigation accuracy.

Evidence JSON: [imu_24_characterization.json](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/imu_research/imu_24_characterization.json).

---

## 4. Phase 4 — Multi-IMU Fusion Experiments ([tools/imu_fusion_experiments.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/imu_fusion_experiments.py))

Out-of-sample protocol on isothermal `ride_0011` (`0.17–6.00 h`, `2.10M` frames): training weights/covariances fitted strictly on first `2.92 h` and scored on held-out `2.92 h` across `N in {1, 2, 4, 6, 8, 12, 16, 24}` (`24` subsets at `N=1`, `16` diverse geometric+random subsets for `N=2..16`).

### 4.1 Scaling vs. `1 / sqrt(N)` & Correlated Model $\sigma_N = \sigma_1 \sqrt{(1-\rho)/N + \rho}$

| Metric (Out-of-Sample Median) | `N=1` | `N=4` (Arith / BLUE) | `N=8` (Arith / BLUE) | `N=16` (Arith / BLUE) | `N=24` (Arith / BLUE) | Gain (`1 -> 24`, Ideal `4.90x`) | Fitted $\rho_{\mathrm{eff}}$ |
|---|---|---|---|---|---|---|---|
| Gyro Z `100 Hz std` (`deg/s`) | `0.04324` | `0.02234 / 0.02141` | `0.01627 / 0.01545` | `0.01143 / 0.01089` | `0.00944 /` **`0.00902`** | `4.58x` (`4.79x` BLUE) | `0.020` |
| Gyro Z `ARW` (`deg/sqrt(h)`) | `0.2940` | `0.1689 / 0.1593` | `0.1263 / 0.1125` | `0.0851 / 0.0782` | `0.0692 /` **`0.0639`** | `4.25x` (`4.60x` BLUE) | `0.050` |
| Gyro Z `BI` (`deg/h`) | `5.50` | `3.87 / 3.85` | `2.97 / 2.75` | `2.37 / 2.08` | `2.04 /` **`1.86`** | `2.70x` (`2.96x` BLUE) | `0.165` |
| Accel Z `100 Hz std` (`mg`) | `0.6617` | `0.4346 / 0.3707` | `0.3530 / 0.2800` | `0.3426 / 0.2020` | `0.2518 /` **`0.1689`** | `2.63x` (`3.92x` BLUE) | `0.154` |
| Accel Z `VRW` (`ug/rtHz`) | `115.3` | `62.1 / 66.2` | `48.7 / 47.1` | `38.9 / 33.2` | `30.8 /` **`27.3`** | `3.75x` (`4.22x` BLUE) | `0.048` |
| Accel Z `BI` (`mg`) | `0.0687` | `0.0614 / 0.0554` | `0.0682 / 0.0475` | `0.0747 / 0.0350` | `0.0584 /` **`0.0320`** | `1.18x` (`2.15x` BLUE) | `0.883` *(arith)* |

### 4.2 Method Trade-Offs, Fault Injection, Compute Cost, & Bandwidth Separation
- **Why Covariance BLUE beats Arithmetic Mean on Accelerometers:** Unweighted `arith_mean` jumps upward at `N=8` and `N=16` whenever a subset includes noisy `U47`/`U61`, stalling `BI_a` at `0.0584 mg`, whereas regularized out-of-sample `cov_blue` downweights high-variance/RTS chips and cuts `BI_a` by `2.15×` (`0.0320 mg`) and `std_a` by `3.92×` (`0.1689 mg`).
- **Huber M-Estimator (`huber_m`) Robustness:** Under a `+1.0 dps` single-chip fault (20% duty cycle) at `N=24`, `huber_m` yields **`0.00292 dps` RMSE** vs `0.00650 dps` (`coord_median`), `0.01046 dps` (`cov_blue`), and `0.01863 dps` (`arith_mean`) — a **`6.4×` fault rejection advantage**.
- **Pure-Python Host Cost (`us/frame` at `N=24` vs `10,000 us` budget):** `arith_mean = 0.41 us`, `coord_median = 1.46 us`, `cov_blue = 4.16 us`, `inv_var = 4.49 us`, `huber_m = 20.53 us` (`0.21%` of 10 ms period).
- **Kalman Temporal Filter Caution:** `kalman_slow_rw` drops stationary `std` to `0.1097 mg` / `0.00131 dps`, NOT because of spatial fusion gain beyond `sqrt(24)`, but via temporal low-pass bandwidth shrinkage (`ENBW << 50 Hz`), which induces lag on dynamic turns and is strictly reported separately.

Evidence figures: [imu_07_scaling_vs_sqrtN.png](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/imu_research/plots/imu_07_scaling_vs_sqrtN.png), [imu_08_fusion_methods_comparison.png](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/imu_research/plots/imu_08_fusion_methods_comparison.png); JSON: [imu_fusion_experiments.json](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/imu_research/imu_fusion_experiments.json).

---

## 5. Phase 5 — Unmodified `NavESKF` Subset & Hardware Replay Results ([tools/nav_experiment_harness.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/nav_experiment_harness.py))

Subsets `N in {1, 4, 8, 16, 24}` were passed to unmodified [tools/nav_eskf.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/nav_eskf.py) using `ArrayCalibration.imus[i].enabled` paired with frame `valid` bitmasking (`mask_frames_subset()` so `start_calibration()` cannot re-enable masked chips):
- **Dynamic Simulation (`multipose_cal_nav` `±4 g / ±500 dps`, 2 seeds × 2 subsets):**
  - `square`: Forward RMSE improves monotonically from **`3.83 mm`** (`N=1`) -> **`2.00 mm`** (`N=4`) -> **`1.76 mm`** (`N=8`) -> **`1.18 mm`** (`N=16`) -> **`1.08 mm`** (`N=24`, `3.55×` reduction).
  - `mixed`: Forward RMSE improves from **`6.58 mm`** (`N=1`) -> **`3.71 mm`** (`N=4`) -> **`3.27 mm`** (`N=8`) -> **`2.14 mm`** (`N=16`) -> **`1.88 mm`** (`N=24`, **`3.50×` reduction**, `0.14 mm` final error). Active `±16 g / ±1000 dps` firmware matches closely (`6.68 -> 1.89 mm`) on these trajectories when multi-pose calibrated.
  - **Bias-Only Quick Calibration Failure Without Multi-Pose Calibration (`quick_cal_nav`):** Including gross-offset `IMU 4` blows up `N=1` (`19.14 m` mixed, `7.16 m` square) and `N=4` (`11.35 m` mixed, `4.35 m` square), until `N >= 16` array voting isolates outlier chips (`5.68 mm` at `N=16`, `4.43 mm` at `N=24` mixed).
  - **Low-ZUPT `glide_low_zupt` Caveat:** RMSE saturates at `3.25–3.77 cm` (`10.2–11.6 cm` final) across `N=1..24`, governed by shared multi-pose calibration residual rather than single-chip white noise.
- **Real 120 s `ride_0011` Hardware Replay (`eval_hardware_open_loop_and_zupt`):** With ZUPT enabled, all subsets hold `<= 2.05 mm` drift (`0.000 m` for `N>=4`). With ZUPT + planar constraints disabled (pure unaided strapdown), 120 s drift drops **`5.2×`** from **`331.44 m`** (`N=1 U54`) and **`323.41 m`** (`N=1 U45`) to **`83.08 m`** (`N=4`) -> **`76.30 m`** (`N=8`) -> **`62.52 m`** (`N=16`, 15 healthy) -> **`63.87 m`** (`N=24`, 22 healthy), all executing at `0.35–0.92 ms/frame` (<10% of `10 ms` tick).

Evidence: [nav_09_eskf_subset_comparison.png](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/imu_research/plots/nav_09_eskf_subset_comparison.png), [nav_experiment_benchmark.json](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/imu_research/nav_experiment_benchmark.json), [NAV_EXPERIMENT_FRAMEWORK.md](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/docs/NAV_EXPERIMENT_FRAMEWORK.md), and [UWB_VALIDATION_PLAN.md](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/docs/UWB_VALIDATION_PLAN.md).
