# NavKF Phase 6 — Independent UWB Validation Plan (Paused After P04)

## 1. Current Campaign Freeze State

Physical UWB calibration is **formally paused after P04** (`HORIZONTAL_INSTALLATION_P04`).
All existing calibration datasets, frozen-model validation artifacts, plots, and dashboard state remain preserved, and the UWB subsystem **MUST remain marked `UNCALIBRATED` globally (`calibrated = false`)** until independent multi-region and hold-out verification is completed.

| Quantity / Asset | Verified Value / Location | Status |
|---|---|---|
| Fixed Wall Anchors (`A1`, `A2`) | `A1 = (0.00, 0.00, 2.22) m` (`AncID:1`), `A2 = (2.00, 0.00, 2.22) m` (`AncID:0`) | Preserved fixed |
| Mobile Tag (`T1_PHYSICAL`) | `0528009071802376 / 2376`, `z_tag = 0.08 m` on STM32 `UART4` | Read-only preserved |
| Calibration Set (`P01–P04`) | `P01 (1.067, 1.296)`, `P02 (0.20, 2.80)`, `P03 (1.80, 2.80)`, `P04 (1.00, 2.80)` | Preserved immutable |
| Region-Validated Phase Model | `Y = 2.80 m` slice only (`P02–P04`, `s = +1, K = 155.5° / 154.0°`) | Region-specific only |
| Steep-Elevation Gap (`P01`) | `-65.19°` (`A1`) / `+165.91°` (`A2`) phase departures unresolved | Open physical gap |
| **Untouched Hold-Out (`Dataset B`)** | **`V01_HOLD = (0.60, 2.20, 0.08) m`**, **`V02_HOLD = (1.40, 3.40, 0.08) m`** | **UNTOUCHED** |

## 2. Validated Phase-Region Policy and Scientific Claims

1. **No extrapolation of `Y = 2.80 m` phase calibration:** Do NOT apply the fitted linear PDoA model (`K ~ 155°`) outside its empirically verified domain (`Y ∈ [2.20, 3.50] m`, `elevation >= -42°`, `|cos(theta_H)| <= 0.60`), as enforced automatically by `ValidatedPhaseRegion` in [tools/uwb_adaptive.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/uwb_adaptive.py).
2. **All absolute accuracy claims are preliminary:** `P01–P04` range (`0.1030–0.1942 m` offline adaptive RMSE) covers only four stationary points, three of which share `Y = 2.80 m` and two of which (`P01` tape-derived, `P04` displacement-derived) carry survey uncertainty.

## 3. Prerequisites Before Resuming Physical Captures

Do **NOT** initiate any new physical UWB capture until the user explicitly confirms physical robot movement and surveyed coordinates. When resumed:

### Stage A — Near-Range / Steep-Elevation Coverage (`P05`, `P06`)
1. Confirm physically surveyed `(X, Y, z_tag)` at **`P05 = (0.35, 1.50, 0.08) m`** (elevation `≈ -52°`, matching `P01`'s steep regime) and an off-center near point **`P06`** (e.g., `(1.65, 1.60, 0.08) m`).
2. Record `310 s` simultaneous stationary UWB (`127.0.0.1:5106`) and IMU (`127.0.0.1:5103`).
3. Evaluate the frozen `P01–P04` `R1` range model and `Y = 2.80 m` phase model **strictly before any refitting** to determine whether steep-elevation departures stem from elevation-dependent patch pattern (`f(az, el)`), polarity/wrapping, or wall-reflection multipath.

### Stage B — Untouched Independent Hold-Out Validation (`Dataset B`)
1. Only after freezing all calibration models from `Dataset A` (`P01–P06`), move the robot to **`V01_HOLD = (0.60, 2.20, 0.08) m`** and **`V02_HOLD = (1.40, 3.40, 0.08) m`**.
2. Neither `V01_HOLD` nor `V02_HOLD` may EVER be used to tune parameters, thresholds, or weights.
3. Require pre-registered acceptance gates across **both** hold-out points before promoting calibration beyond `PRELIMINARY`:
   - 2D RMSE `<= 0.15 m`, `R95 <= 0.25 m`, `valid_rate >= 10 Hz`, zero unflagged `STALE`/`AMBIGUOUS` jumps, and confirmed monotonic residuals across both `0 ms` and `±12.95 ms` TDMA slots.

### Stage C — Dynamic Reference Evaluation (`Dataset C`)
1. Record moving robot trajectories (`>= 20 m` paths, loops, and stops) concurrently with `NavKF` IMU streaming and optically/tape-surveyed checkpoints.
2. Evaluate `AdaptiveUwbLocalizer` strictly offline as an independent evaluation reference (`zero` UWB-to-INS injection into [tools/nav_eskf.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/nav_eskf.py)) after applying validated STM32-to-Pi clock mapping with quantified temporal alignment uncertainty (`<= 5–10 ms`).
