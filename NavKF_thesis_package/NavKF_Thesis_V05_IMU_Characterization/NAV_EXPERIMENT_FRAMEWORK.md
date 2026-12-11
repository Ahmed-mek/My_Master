# NavKF Phase 5 — Multi-IMU Navigation Experiment & Evaluation Framework

## 1. Architectural Separation and Invariants

- **Production ESKF Unchanged:** Production [tools/nav_eskf.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/nav_eskf.py) (`NavESKF`) MUST remain untouched during IMU characterization and UWB development.
- **Subset Selection Without Forks:** Offline experiments in [tools/nav_experiment_harness.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/nav_experiment_harness.py) isolate `N in {1, 4, 8, 16, 24}` configurations strictly by setting `ArrayCalibration.imus[i].enabled` and scaling `ArrayCalibration.noise["n_imu"] = N`, passing the unaltered calibration object to `NavESKF`.
- **Decoupled UWB Evaluation Reference:** UWB estimates (`AdaptiveUwbLocalizer`) serve strictly as external evaluation truth. UWB measurements MUST NEVER be injected into `NavESKF` state or covariance updates.

## 2. Experimental Matrix for Single-IMU vs. Multi-IMU Navigation

Every trajectory benchmark compares `N in {1, 4, 8, 16, 24}` across multiple balanced chip subsets to avoid selection bias, evaluated under three sensor/calibration regimes:
1. **Calibrated Navigation Profile (`±4 g`, `±500 dps`, `800 Hz ODR`, `25 Hz BW`)** with multi-pose calibration (`tools/nav_calib.py`) eliminating cross-axis misalignment and scale errors.
2. **Active Vehicle Firmware Profile (`±16 g`, `±1000 dps`, `800 Hz ODR`, `25 Hz BW`)** reflecting the active STM32 binary logging scale (`flags = 8`), quantifying ADC LSB quantization penalty during slow-motion maneuvers.
3. **Quick Static Bias-Only Calibration (`start_calibration()`)** demonstrating common-mode misalignment/scale error persistence regardless of `N`, and sensitivity to uncalibrated bad chips (`IMU 4 / 19` in simulation).

### Trajectory Suite
- **Stationary Long-Hold & Open-Loop ZUPT-Off Test (Real `.bin`):** Replays verified 24-IMU stationary recordings (`ride_0011`, `rest.bin`) with `zupt_enabled=False` vs `zupt_enabled=True` to test pure strapdown velocity/position runaway vs ZUPT/ZARU lock.
- **Square Loop (`scenario_square`):** Orthogonal translation + 90 deg turns + ZUPT stops testing heading stability (`ARW`, `BI_g`) and planar velocity integration.
- **Mixed Curvilinear Path (`scenario_mixed`):** Combined arcs and straight accelerations stressing lever-arm centripetal terms and cross-axis misalignment.
- **Low-ZUPT Continuous Glide (`scenario_glide`):** Prolonged motion between rare stops where white velocity/angle random walk (`VRW`/`ARW`), bias stability, and dynamic scale calibration dominate.

## 3. Standard Metrics and Dataset Schemas

### Navigation Metrics
- **Forward Path RMSE (`path_fwd_rmse_m`) & Smoothed RMSE (`path_sm_rmse_m`):** 2D Euclidean RMS error across moving samples (`not still`).
- **Stop Error (`stop_rms_m`) & Terminal Drift (`final_pos_err_m`):** Position residual at ZUPT dwell segments and trajectory end.
- **Consistency (`NEES`):** Mean 2D Normalized Estimation Error Squared against filter `P[0:2, 0:2]` (ideal expectation `= 2.0`).
- **Runtime Budget (`cpu_ms_per_frame`):** Host per-sample execution time benchmarked against the real-time `10.0 ms` (`100 Hz`) ceiling.

### Synchronized IMU + UWB Reference Format (Future Dynamic Campaigns)
Dynamic trials saved under `logs/dynamic/<trial_id>/` SHALL pair immutable binary IMU files (`part_XXXX.bin`, `478 B` v3) + raw/normalized UWB (`uwb_raw.jsonl`, `uwb_norm.jsonl`) with a sidecar `sync_manifest.json`:
- `stm32_to_pi_slope`: calibrated OLS/piecewise slope mapping STM32 TIM2 `t_us` (`64 MHz HSI`, observed `~+4236..+4519 ppm` fast vs wall) to Pi monotonic seconds (`sigma_t <= 5 ms`).
- `stm32_to_pi_offset_s`: segment intercept recomputed across any STM32 reboot or TCP reconnect boundary.
- `uwb_adaptive_ref`: per-epoch `AdaptiveUwbLocalizer` states (`VALID` modes vs `PREDICTION_ONLY`/`STALE`/`UNCALIBRATED`). Scoring pairs `ins_pose` against UWB **only** during `VALID` states within calibrated/validated regions (`abs(dt) <= 2 * sync_uncertainty_ms`).

## 4. Machine-Learning Data Hygiene Rule

**Strict Prohibition:** Future ML/hybrid INS odometry or bias-compensation models **MUST NOT** be trained for position/displacement estimation using stationary-only recordings (`ride_0011`, `ride_0013` static runs). Stationary captures provide valid training supervision **only** for zero-velocity classification thresholds, static thermal bias curves (`T_i -> b_i`), and broadband sensor noise covariances. Supervised dynamic INS/ML trajectory models require genuinely moving Dataset C captures with independent UWB/optical reference trajectories.
