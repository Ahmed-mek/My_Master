# NavKF V06 — Multi-IMU Calibration, Systematic Error Compensation, Navigation Attribution, and Pico W Readiness Audit

> **Scientific Integrity & Boundaries:**  
> 1. Production [tools/nav_eskf.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/nav_eskf.py) remains **strictly unmodified** (`git diff tools/nav_eskf.py` is empty).  
> 2. Raw hardware binary captures (`rest.bin`, `poses.bin`, `ride_0008`, `ride_0011`, `ride_0013`) remain **strictly unmodified**.  
> 3. Physical UWB calibration remains **paused after `P04`** (`calibrated = false`, `V01_HOLD`/`V02_HOLD` untouched, **zero UWB-to-INS injection**).  
> 4. All cross-dataset thermal fits obey strict **unbroken session-disjoint anti-leakage** (`Train: ride_0013 Seg 0 [0:776,000]` $\rightarrow$ `Test: unseen ride_0008 Seg 0 [0:478,000]` & `ride_0011 [12k:2.286M]`).  
> 5. Zero hardware flashing, resets, or Pi service restarts were performed during V06.

---

## 1. Existing Calibration Infrastructure Audit

| Module / Tool | Verified Capabilities Implemented | Validated on Hardware? | Open Gaps Addressed in V06 |
|---|---|---|---|
| [tools/nav_array.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/nav_array.py) | Rigid-body `LEVER_ARMS` (`10 mm` pitch), `ImuCal` (`A, b_a, G, b_g0, k_g, t0, r`), `ArrayFusion` Huber (`k=2.0`) + 13-strike suspend / 25-frame readmit | Validated on `rest.bin` & dynamic `nav_sim` | Static poses only; per-chip thermal slopes `k_g` / `k_a` left `0`; steady-state bimodal RTS bursts below `delta_a` not suppressed |
| [tools/nav_calib.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/nav_calib.py) | `find_static_segments`, ellipsoid accel `A, b_a`, relative gyro `G, b_g0`, lever arms `r` | Validated in `nav_sim` (`test_nav.py`) | Strict stationarity yields only `1` segment on handheld `poses.bin`; no missing-`-Z` conditioning warning or online dashboard wizard |
| [tools/nav_allan.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/nav_allan.py) | Per-IMU OADEV & `cov_train` covariance export into calibration JSON | Applied on `ride_0011` (`V05`) | Did not auto-diagnose bimodal RTS vs static zero-$g$ bias vs broadband ARW |
| [tools/imu_characterize.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/imu_characterize.py) | Vectorized 24-IMU OADEV (`4.573k s` max $\tau$), Welch PSD (`47.864 Hz`), `24x24` HP/LP correlation, cold-start slopes | Validated on `5,005,571` HW frames | Reported single-session linear thermal slopes without bump-excluding or cross-dataset generalization check |
| [tools/imu_fusion_experiments.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/imu_fusion_experiments.py) | `N=1..24` out-of-sample Mean / Median / InvVar / `cov_blue` / `huber_m` / `kalman_slow_rw` | Validated on `ride_0011` (`V05`) | Fixed static covariance weights cannot reject real `9.74 mg` RTS bursts (`U47`) dynamically |
| [tools/nav_experiment_harness.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/nav_experiment_harness.py) | Unmodified `NavESKF` subset bitmask wrapper & dynamic/hardware replay harness | Verified via `test_nav_harness.py` | V05 replayed single `120 s` window (`63.8703 m`); V06 adds multi-window (`N=5`), error attribution, & thermal/RTS replays |
| **V06 Additions** | [imu_outlier_forensics.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/imu_outlier_forensics.py), [imu_calibration_v06.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/imu_calibration_v06.py), [imu_fusion_v06.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/imu_fusion_v06.py), [nav_v06_experiments.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/nav_v06_experiments.py), [imu_sixpos_wizard.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/imu_sixpos_wizard.py) | Verified offline + 6-pos wizard unit suite | Physical 6/12-position board capture (`/calib`) + rotary-table gyro scale capture awaiting operator execution |

---

## 2. Verified `GyroUpCard V9.0` Coordinate System & Hardware Geometry

Verified directly from KiCad PCB layout (`GyroUpCard.kicad_pcb`),silkscreen arrows, TDK ICM-42670-P Datasheet (`DS-000451`, Figs. 4 & 15), and multi-axis `poses.bin` polarity checks:

- **Uniform Chip Rotation:** All 24 ICs (`U45..U68`) sit at **`rot_deg = 0.0 deg`** with Pin-1 (`AP_SDO`) at local `(-1.2625, -0.75) mm` (top-left). Wait-state axis sign swaps on PCB traces or SPI buses do **not** exist (`0/24` swapped chips).
- **Physical Frame Convention:**
  - **`+X`:** Rightward along rows (`R1 -> R6`, `SPI1 -> SPI6`, `U45 -> U65`), aligned with silkscreen `+X ->`.
  - **`+Y`:** Upward along columns (`C1 -> C4`, `CS1 -> CS4`, `U45 -> U48`), away from bottom connector `J1(64.98, 73.2) mm`, aligned with silkscreen `+Y ^`.
  - **`+Z`:** Out of the top chip face (`+X x +Y`), matching TDK Datasheet Fig. 15.
- **Exact Lever Arms & Edge Clearances:** Array centroid lies at `(65.0, 30.0) mm` (`sum r_i = [0, 0, 0] m`), uniform grid pitch `10.00 mm`, maximum corner radius **`29.15 mm`** (`U45, U48, U65, U68`). Breakaway V-score line sits at `y_kicad = 60.0 mm` (`15.0 mm` below `C1` chips `U45, U49, U53, U57, U61, U65`), and mounting holes `H1..H4` sit `14.14–36.06 mm` from chips.
- **Dynamic Rotational Leverage:** Uncompensated rigid-body transport at the extreme `29.15 mm` corners reaches **`36.22 mg`** centripetal acceleration at `200 deg/s` and **`148.65 mg`** tangential Euler acceleration at `50 rad/s^2`.

---

## 3. Root-Cause Forensics of Problematic IMUs (`U61`, `U52`, `U47`, `U45`, `U65`)

Evidence from [tools/imu_outlier_forensics.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/imu_outlier_forensics.py), [logs/imu_research/v06_problematic_imus.json](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/imu_research/v06_problematic_imus.json), and `logs/imu_research/plots/v06_01_outlier_forensics.png`:

1. **SPI, Full-Scale, & Self-Test Integrity Verified:** Across `rest.bin` (`6,023` frames, `+-4g / +-500 dps`), `poses.bin` (`4,963` frames, `+-4g / +-500 dps`), `ride_0011` (`2,286,620` frames, `+-16g / +-1000 dps`), and `ride_0013` (`1,811,303` frames), **all four captures recorded `0` CRC errors, `0` sequence gaps, and `24/24` valid bits every frame**. On multi-orientation `poses.bin`, **`lower_8bit_stuck_anomalies = {}`** across all 144 channels (`0` stuck SPI lines). TDK factory self-test passed `3/3` on all targets (`logs/hil/gnss-bringup-selftest-20261125.txt`). Comparing `rest.bin` (`4g`) against `ride_0011` (`16g`) revealed a constant `+70.9..+72.7 mg` `x`-offset common to all 24 IMUs (consistent with a `~0.41 deg` desk pitch difference between `2026-11-25` and `2026-12-09`), confirming exact `2048` vs `8192 LSB/g` driver scaling.
2. **Physical Defect Taxonomy:**

| IMU (Grid) | Static Noise Rank (V05) | Primary Measured Anomaly | Root Cause Proven by Vector + Time-Series Forensics | Recommended Action |
|---|---|---|---|---|
| **`U61` (`R5C1`, `idx 4`)** | #17 (`Gz`) / Bad Accel | `\|a\| = 14.841 m/s^2`; `poses_fit b_norm = 427.13 mg` (`b_z = +4.184 m/s^2`); `-50.23 mg` `rest->r11` shift | **Type A — Constant additive Z-axis zero-$g$ stress offset** (rot `0.142 deg` vs H19, scale dev `+0.492%`, `-3.3951 mg/C` thermal slope, `+63 mg` date hysteresis); `pose_resid = 0.0243 m/s^2` (`2.48 mg`) once calibrated | **Keep & Calibrate** (`M4` cuts `poses` RMSE `161.37 -> 0.257 mg`); downweight for `z` thermal drift |
| **`U52` (`R2C4`, `idx 19`)** | #19 (`Gz`) | `\|a\| = 12.167 m/s^2`; `1.931 deg` naive rest tilt; `poses_fit b_norm = 196.36 mg` (`b_y = +0.2035, b_z = +1.9133 m/s^2`) | **Type A — Additive Z/Y solder-stress offset + real `0.805 deg` package tilt** (cross-axis `1.382%`, `-2.489 mg/C`; naive single-pose `1.931 deg` angle was inflated by uncalibrated `b_y`); `pose_resid = 0.0186 m/s^2` | **Keep & Calibrate** (`M4` cuts `poses` RMSE `73.60 -> 0.200 mg`) |
| **`U47` (`R1C3`, `idx 12`)** | **#24 (Worst)** | `BI_a = 0.2270 mg`; `acc_max_step = 9.512 mg`; `1s span_z = 10.96 mg`; `10s >6sigma jumps = [564, 6, 862]` | **Type B — True bimodal `9.74 mg` two-state Random Telegraph Signal (RTS)** on accel Z (`SE_z = 0.041 mg`, unremovable by linear calibration!) + `110.78 mdps` `gz` span | **Must Gate Dynamically** via Adaptive Covariance BLUE (`3.5 sigma`) or exclude from clean baseline |
| **`U45` (`R1C1`, `idx 0`)** | **#23** | `BI_gz = 16.01 deg/h`; `acc_10s_jumps = [20, 11, 1088]`; `acc_max_step = 1.931 mg`; `rot = 0.704 deg` | **Type B (mild) — Low-level `~2.0 mg` Z RTS** (`1s span = 3.468 mg`) paired with elevated gyro random-walk instability near edge `R1C1` (`15 mm` from breakaway score) | Downweight cleanly via inverse variance / Adaptive BLUE |
| **`U65` (`R6C1`, `idx 5`)** | **#22** | `ARW = 0.490 deg/rth`; `bias_norm = 3.14 mg`; `rot = 0.090 deg`; `1s span_a = 1.646 mg` | **Type C — Elevated broadband white MEMS gyro ARW** on clean accelerometer die (no zero-$g$ failure, no RTS step) | **Keep Active** weighted by `Sigma_tr^{-1}` BLUE (`~3.4x` lower weight than `U54`) |

---

## 4. `poses.bin` Audit, Accelerometer Calibration Models, & Identifiability

Auditing `poses.bin` (`49.62 s`, `4,963` frames) proves why strict calibration failed previously and establishes exact matrix conditioning across model orders ([tools/imu_calibration_v06.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/imu_calibration_v06.py), [logs/imu_research/v06_calibration_and_temp.json](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/imu_research/v06_calibration_and_temp.json)):

- **Handheld Hold Coverage Defect:** Strict `nav_calib.find_static_segments` accepts only `1` segment (`+Z`). Relaxed segmentation (`|w| < 4.5 dps`, `a_std < 0.25 m/s^2`, `g_std < 3.0 dps`) recovers `11` holds (`+Z, -X, +X, +Y, -Y`), but **`steady_neg_z_hold_exists = False`**: only `171` dynamic spin frames reach `a_z < -7.5 m/s^2` (`min = -13.73 m/s^2`, `median |w| = 106.05 dps`). Consequently, missing `-Z` leaves an array-mean `b_z <-> s_z` coupling (`+26 mg` shared zero-$g$ bias vs `-Z` unobserved).
- **Accelerometer Model Comparison on `poses.bin` (`11` holds):**

| Model Order | Params | Med / Max `cond(J)` | `Healthy-19` RMSE (`mg`) | `U61` RMSE (`mg`) | `U52` RMSE (`mg`) | Inter-IMU Agree (`mg`) | Inter-IMU Angle (`deg`) |
|---|---|---|---|---|---|---|---|
| `M0 Raw Uncal` | 0 | `1.00 / 1.00` | `9.558` | `161.370` | `73.596` | `96.550` | `5.068` |
| `M1 Bias-Only` | 3 | `1.71 / 1.72` | `0.857` | `2.365` | `1.090` | `7.919` | `0.452` |
| `M2 Diag Scale + Bias` | 6 | `67.16 / 70.46` | `0.379` | `0.282` | `0.313` | `7.901` | `0.452` |
| `M3 Upper-Tri Affine` | 9 | `303.33 / 368.10` | `0.261` | `0.257` | `0.200` | `6.445` | **`0.369`** |
| `M4 Huber LM Affine` | 9 | `303.33 / 368.10` | **`0.261`** | **`0.257`** | **`0.200`** | **`6.445`** | **`0.369`** |

- **Synthetic Pose-Count Conditioning (`identifiability_synthetic_conditioning`):**
  - `6` exact or `±5 deg` tilted orthogonal faces **fail 9-parameter cross-axis identifiability** (`upper_tri cond(J) = 1160.43` / `1673.57`, `max SE(scale) = 30.06% / 50.45%`, `max SE(bias) = 81.38 mg`), whereas **`diag_scale_bias` (6p)** stays rock-solid (`cond(J) = 9.97 / 10.45`, `max SE(scale) = 0.031% / 0.063%`, `max SE(bias) = 0.307 / 0.624 mg`).
  - Adding `6` balanced `45 deg` oblique wedge poses (`12_poses_balanced`) collapses `upper_tri` conditioning by two orders of magnitude to **`cond(J) = 13.86`** (`max SE(scale) <= 0.163%`, `max SE(bias) <= 0.582 mg`); `18` balanced poses lowers this further to **`cond(J) = 9.93`** (`max SE(scale) <= 0.076%`).
- **Rotation vs. Gravity-Only Alignment:** Single-pose gravity alignment constrains only **2 rotational DoF** (roll and pitch); `12`-pose full-sphere calibration plus common-vector alignment recovers **3-DoF relative chip-to-chip rotations** (`inter-sensor angle 0.635 deg -> 0.369 deg`), while **1 global yaw around PCB `+Z` remains unobservable** without external heading/velocity or turntable reference.
- **Relative Gyroscope Agreement (`poses.bin` spin segments):** Across `1,200` dynamic frames (`|w| > 25 dps`, `max = 344.1 dps`), chips agree closely in *relative* scale (`median |dev| = 0.061%`, `max = 0.357%`, residual `1.307 dps`), while **absolute gyroscope scale factor remains strictly uncalibrated** pending the guided rotary protocol in [docs/SIX_POS_CALIBRATION_PROTOCOL.md](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/docs/SIX_POS_CALIBRATION_PROTOCOL.md).

---

## 5. Cross-Dataset Thermal Compensation & Gyroscope Bias Validity Horizon

Using strict unbroken session-disjoint evaluation (**Train:** `ride_0013 Seg 0 [0:776,000]`, `+8.63 C`; **Test 1:** `ride_0008 Seg 0 [0:478,000]`, `+5.01 C`; **Test 2:** `ride_0011 [12k:2.286M]`, settled `28.3 -> 30.0 C`):

- **Cross-Dataset Gyro & Common-Tilt-Removed Accel Transfer (`v06_calibration_and_temp.json`):**

| Model (Frozen from `r13 Seg 0`) | `r08` Unseen Warm-Up Gyro Drift (`mdps`) | `r11` Unseen Settled Gyro Drift (`mdps`) | `r08` Diff. Accel Drift (`mg`) | `r11` Diff. Accel Drift (`mg`) | Notes |
|---|---|---|---|---|---|
| `constant` (Start-zeroed only) | `91.202` | `27.748` | `2.453` | `1.716` | Uncompensated `~+5 C` ramp dominates `r08` |
| `ols_linear` | **`41.585`** | **`23.074`** | **`1.024`** | `1.785` | Cuts `r08` warm-up drift `-54.4%` (`raw` `120.68`) |
| `huber_linear` | `46.884` | `23.259` | `1.089` | `1.785` | Selected safe default (resists outlier pulls) |
| `poly2` (**Rejected**) | `40.362` | `27.044` (`raw 35.260`) | `0.950` | `1.833` | Extrapolation degrades unseen isothermal `r11` |

- **Physical Desk-Creep Warning:** All Healthy-19 accelerometers in `ride_0013 Seg 0` creep together by `[-7.3, +0.2, -5.0] mg` (physical bench/mount settling under warm-up), whereas `a_x` stays `-0.2 mg` in `ride_0008`. Removing array common-mode shows true per-chip differential accel thermal sensitivity is minor (`< 0.3 mg/C`), except stressed **`U61` (`-3.3951 mg/C`)** and **`U52` (`-2.489 mg/C`)**.
- **Empirical Single-Gyroscope Bias Validity Horizon (Rolling Origins Out-of-Sample):**

| Horizon $\tau$ (s) | `r11` Isothermal Uncomp (`mdps`) | `r11` + `r13` T-Comp (`mdps`) | Eq. Heading Error (`deg`, 1-IMU) | `r08` Warm-Up Uncomp (`mdps`) | `r08` + `r13` T-Comp (`mdps`) | Eq. Heading Error (`deg`, T-Comp) |
|---:|---:|---:|---:|---:|---:|---:|
| `10` | `2.76` | `2.75` | `0.03` | `4.24` | `3.94` | `0.04` |
| `30` | `3.17` | `3.15` | `0.10` | `5.38` | `4.74` | `0.14` |
| **`60`** | **`3.67`** | **`3.63`** | **`0.22`** | `7.13` | `5.90` | `0.35` |
| `300` | `4.60` | `4.53` | `1.38` | `20.91` | `15.07` | `4.52` |
| `900` | `5.42` | `5.24` | `4.88` | `42.83` | `30.52` | `27.46` |
| `3600` | `9.03` | `8.12` | `32.51` | `68.93` | `74.94` | `269.78` |
| `10800` | `19.57` | `15.89` | `211.36` | — | — | — |
| `21600` | `39.64` | `30.98` | `856.20` | — | — | — |

Practical operational rule: soak telemetry **`>= 15–20 min`** before high-precision six-position capture, or refresh ZARU every **`<= 60 s`** during settled operation.

---

## 6. Hardened Pico W Wi-Fi Readiness Audit (UWB Paused After `P04`)

UWB localization stays formally **paused (`calibrated = false`, `V01_HOLD` & `V02_HOLD` untouched)**. Offline inspection of [pico/uwb_bridge/src/uwb_wifi_gateway.c](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/pico/uwb_bridge/src/uwb_wifi_gateway.c), [pico/uwb_bridge/CMakeLists.txt](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/pico/uwb_bridge/CMakeLists.txt), and [tools/test_uwb_wifi_gateway.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/test_uwb_wifi_gateway.py) establishes:

- **Verified Binary Separation & Rollback Safety:**
  - Active live USB CDC firmware: `build/pico-uwb-diag/navkf_pico_uwb_diag.uf2` (`SHA-256: 2f29e5a7228242ba52794fc38fa39d47c7ae198f3b90d3729ffe8e5887ea2434`), **untouched**.
  - Verified Pico rollback images preserved in `build/pico-rollback/`: `flash-original.uf2` (`4,194,304 B`) and `known-probe.uf2` (`678,400 B`, `logs/uwb/20261208-232500-pico-four-uart/rollback-device.log`).
  - Staged offline Wi-Fi firmware: `build/pico-uwb-wifi/navkf_pico_uwb_wifi.uf2` (`SHA-256: 0361726f2d96d3c35117c05c1ffa1611199d248a213100cbe33b163f01c22602`); private credential override header `pico/uwb_bridge/config/wifi_config.local.h` present with owner-only `0600` permissions (never read or logged).
- **Gateway Protocol & Link Reliability Audit (`v1.0.1`, `TCP:5201`, `PROTOCOL_VERSION=2`):**
  - Preserves all 4 UART links (`UART0`, `UART1`, `PIO UART A/B` at `115200 8N1`), `1024 B` RX rings, `256 B` TX rings, `2500 us` raw idle flush, and `time_us_64()` microsecond ingress timestamps (`pico_rx_us` / `pico_tx_us`).
  - Appends `net_seq`, `pico_tx_us`, and `CRC-16/CCITT (0x1021)` per NDJSON line, filters TCP AT traffic (`is_ro_at`), enforces `8192 B` bounded non-blocking TCP TX ring (`NET_STALL_CLOSE_US = 5 s`), `tcp_nagle_disable()`, `SOF_KEEPALIVE (4000/1000/3 ms)`, `2–15 s` CYW43 reconnect backoff, `50 ms` `USB_TX_GRACE_US` USB decoupling, `2000 ms` watchdog, and `PING [token]` RTT echo.
- **Boundary:** Mock-TCP failure/reconnection/gap/CRC unit tests (`test_uwb_wifi_gateway.py`) pass offline; **over-the-air CYW43 RF latency and BOOTSEL flash remain unverified** until physical Pico BOOTSEL access is available.

---

## 7. Repeat Multi-IMU Fusion (`N = 1..24`) & Fault-Aware Adaptive Covariance BLUE

Evaluated strictly out-of-sample on `ride_0011` (`1.05M` training / `1.05M` held-out frames) and `ride_0008 Seg 0` ([tools/imu_fusion_v06.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/imu_fusion_v06.py), [logs/imu_research/v06_fusion_comparison.json](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/logs/imu_research/v06_fusion_comparison.json), `v06_04_fusion_before_after_calib.png`):

- **Calibration Impact on Static Gravity Residual (`|a| - g` RMSE on unseen `ride_0011` without re-zeroing):**
  - `Raw Uncal (All 24 ArithMean)`: `N1=31.77, N4=31.19, N8=51.51, N16=61.42, N24=58.68 mg` (`Huber N24 = 31.96 mg`).
  - `Cal M4 (All 24 ArithMean)`: `N1=2.50, N4=2.23, N8=3.86, N16=5.84, N24=5.47 mg` (`Huber N24 = 2.54 mg`, **`10.7x–12.6x` improvement**!).
  - `Cal M4 Excl (U61, U52)`: `N24 = 2.34 mg` (`Huber = 2.16 mg`, **`25.1x`** vs raw) — removing `U61`/`U52` post-calibration hysteresis stabilizes all subset sizes at `~2.0–2.3 mg`.
  - `Cal M4 TempComp (All 24)` on unseen `ride_0008 (+5 C warm-up)`: gyro drift RMSE drops `52.86 -> 36.08 mdps` (**`-31.7%`**).
- **Fault-Aware Adaptive Covariance BLUE (`gate_sigma = 3.5`, `100`-sample `O(N)` consensus, 4-tier attenuation):**
  - On nominal settled `ride_0011`, `All_24_Calibrated` achieves `gyr_z std = 0.00902 dps` (`ARW = 0.0639 deg/rth`), `acc_z std = 0.1677 mg` (`cov_blue`, `rho_eff = 0.0443`), and `acc_z BI = 0.0317 mg`. Excluding only `U61`/`U52` (`H22`), Adaptive BLUE pushes `acc_z BI` down to **`0.02760 mg`**, matching clean `H19` (`0.02849 mg`) without discarding chips (`0.0285 mg`).
  - Under injected **`10 mg` `U47`-scale RTS accel burst** on `N=24`, Adaptive BLUE holds fused error to **`0.0209 mg`** vs Arithmetic Mean (`0.3038 mg`, **`14.5x` worse**) and coordinate Huber (`0.2636 mg`, **`12.6x` worse**, because `10 mg` sits near instantaneous desk vibration MAD while 1s RMS suppresses noise by `10x`). Under a **`+1.0 dps` gyro step** on `N=24`, Adaptive BLUE reaches **`0.00067 dps`** (`28.1x` below Mean `0.01880 dps`, `6.1x` below Huber `0.00408 dps`).

---

## 8. Open-Loop Drift Attribution & Unmodified `NavESKF` Evaluation

Using an external test harness ([tools/nav_v06_experiments.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/nav_v06_experiments.py)) with `tools/nav_eskf.py` **bit-identical**:

- **Exact V05 Baseline Reproduction:** `ride_0011 [100k:112k]` reproduces **`63.8703 m`** at `120 s` (`10s=0.064, 30s=1.073, 60s=8.303, 120s=63.8703 m`, `n=22`).
- **Multi-Window & Configuration Results (`5` unseen windows including `ride_0008 +5C warm-up`):**
  - `1-IMU U54 Uncal`: median **`331.44 m`** (`[170.7..661.7] m`).
  - `24-IMU Uncal Quick`: median **`31.32 m`** (`[6.74..63.87] m`, anchor `63.87 m`).
  - `22-IMU Cal M4 + Temp (Excl U61, U52)`: lowest multi-window open-loop median at **`27.93 m`** (`[5.16..64.03] m`; `r11_600k` drops to `5.16 m`).
  - `19-IMU Cal M4 + Temp (Excl Prob5)`: `100k` anchor **`54.43 m`** (multi-window median `54.29 m`).
  - `24-IMU Cal M4 + ZUPT`: **`0.0000 m`** across every window (`10s/30s/60s/120s`).
  - *Crucial Finding (`Cal M4` Z-Drift Caveat):* Because `poses.bin` lacked a steady `-Z` hold, `M4` inherited a `~+26 mg` common Z offset, increasing `Z` open-loop drift (`1.76 -> 215.30 m` on `1-IMU U54_calM4`) without impairing horizontal `2D` accuracy — proving the immediate physical necessity of a true `-Z` orientation!
- **Why Open-Loop Hardware Drift Saturates at `30–65 m` (`error_source_decomposition`):**
  1. Synthetic `NavESKF` ablation confirms quadratic `t^2` accel/tilt scaling (`1 mg -> 70.25 m`) vs cubic **`t^3` residual gyro bias** (`1.5 mdps -> 0.039 -> 1.12 -> 9.10 -> 73.38 m` at `10/30/60/120 s`, matching the `ride_0011` `0.064 -> 1.073 -> 8.303 -> 63.870 m` curve!).
  2. STM32 `HSI` `+4337 ppm` clock drift adds only a minor `+0.87%` (`t^2`) / `+1.30%` (`t^3`) gain factor (`5.0 mdps`: `244.59 -> 247.76 m`).
  3. **Controlled Static Calibration Window Sweep:** Simply increasing `quick_cal` from `0.50 s -> 1.80 s -> 5.00 s -> 10.00 s -> 30.00 s` on `ride_0011[100k:112k]` collapses 120 s open-loop drift monotonically: **`149.55 -> 63.87 -> 10.61 -> 5.06 -> 3.75 m` (`40x` reduction!)** by reducing initial leveling & gyro zeroing uncertainty.
- **Dynamic Simulation (`nav_sim`, `nav_v06_experiments.py`):**
  - Nominal `mixed` forward RMSE drops **`2.8x` (`0.524 -> 0.188 cm`, final `0.206 -> 0.014 cm`)** with `24-IMU` calibration (`0.179 cm` when excluding 5 prob IMUs).
  - Under simulated `+6 C` thermal ramp + `10 mg` `U47` RTS stress (`stress_24`): calibrated arrays halve forward RMSE on both `mixed` (**`0.530 -> 0.252 cm`**) and `glide` (**`4.349 -> 2.121 cm`**, final `14.26 -> 6.18 cm`). Note that on nominal zero-ZUPT `glide`, running `quick_cal=False` on `cal_mp` leaves residual start offset (`3.76 cm`) vs `quick_cal=True` (`3.60 cm` fwd, `0.85 cm` final), underscoring the benefit of combining offline `M4` scale/alignment with online static bias refresh.

---

## 9. Guided Six-Position Wizard & Operator First Physical Action

The live calibration wizard is ready on the dashboard at **`/calib`** ([tools/imu_sixpos_wizard.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/imu_sixpos_wizard.py) wired into [tools/eth_imu_dashboard.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/eth_imu_dashboard.py)), with full anatomical instructions in [docs/SIX_POS_CALIBRATION_PROTOCOL.md](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/docs/SIX_POS_CALIBRATION_PROTOCOL.md):
- **Automatic Protections:** `2.0–3.0 s` hands-off settling, `10.0 s` (`1,000`-frame) stationary verification (`|w_std| <= 0.50 dps`, `|a_std| <= 0.045 m/s^2`, `24/24` valid mask), wrong-orientation rejection, and Jacobian condition guard (`cond > 500` auto-downgrades `upper_tri -> diag_scale_bias` if only 6 orthogonal faces are recorded).
- **Mandatory First Step for Physical Calibration:**
  Soak STM32 streaming for `>= 15 min`, open **`/calib`**, lay `GyroUpCard` **flat on a level desk with all 24 IMU chips (`U45..U68`) facing UP (`+Z Upward`, white `J1` edge facing toward you)**, remain hands-off through the `2.0 s` settle + `10.0 s` capture for `POS_Z_POS`, and only then follow the wizard to `NEG_Z_POS` (flipping upside down onto corner standoffs `H1..H4` to directly observe `-Z`).
