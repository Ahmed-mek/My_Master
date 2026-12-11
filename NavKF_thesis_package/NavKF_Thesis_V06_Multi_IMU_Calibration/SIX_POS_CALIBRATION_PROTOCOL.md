# NavKF V06 — Guided Six-Position Calibration & Dynamic Gyroscope Protocol

## 1. Verified Hardware Coordinate Convention (`GyroUpCard V9.0`)

Verified directly against KiCad V9.0 footprint placements (`GyroUpCard.kicad_pcb`), board silkscreen arrows ([fig_gyroupcard_pcb.jpg](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/My_Master/figures/fig_gyroupcard_pcb.jpg)), TDK InvenSense ICM-42670-P Datasheet Figure 4 & Figure 15 (`DS-000451`, Pin-1 corner at upper-left `(-1.2625, -0.75) mm`, zero package rotation across all 24 ICs `U45..U68`), and `poses.bin` hardware polarity checks:

- **`+X` Axis:** Parallel to the long row direction pointing **rightward** (`R1 -> R6`, SPI bus `1 -> 6`, `U45 -> U65`), indicated by the white **`+X →`** silkscreen arrow along bottom row `C1`.
- **`+Y` Axis:** Orthogonal in the PCB plane pointing **upward** (`C1 -> C4`, CS row `1 -> 4`, `U45 -> U48`), indicated by the white **`+Y ↑`** silkscreen arrow along left column `R1`, pointing **away** from the bottom wide white FFC/BTB connector (`J1`).
- **`+Z` Axis:** Orthogonal **out of the top component face** (right-hand rule `+X × +Y = +Z`, side populated with all 24 LGA-14 chips `U45..U68` and corner centroid crosshair `⊕`).
- **Physical Origin & Lever Arms:** Array geometric centroid (`⊕`) between `U54, U58, U55, U59`, with exact uniform `10.00 mm` chip spacing:
  $$\mathbf{r}_i = \left((b - 2.5)\times 10\;\mathrm{mm},\; (r - 1.5)\times 10\;\mathrm{mm},\; 0\right), \qquad b \in \{0..5\},\; r \in \{0..3\}.$$

## 2. Settling & Capture Timing (Derived from Allan Deviation & Thermal Drift)

Based on `ride_0011` (`6.352 h`) Overlapping Allan Deviation and `ride_0013` / `ride_0008` thermal characterization:
- **Pre-Capture Thermal Soak:** Power on STM32 telemetry stream for **`>= 15 minutes`** (preferably `20 minutes`) prior to six-position acquisition so internal die temperatures transition from cold ambient (`~19–22 °C`) to the settled plateau (`~29.5–32 °C`), preventing uncompensated gyroscope warm-up ramps (`up to 43–91 mdps` drift) across consecutive faces.
- **Per-Pose Settling Window:** Minimum **`2.0–3.0 s`** hands-off dwell after placing the board (`2.0 s` flat faces, `2.5–3.0 s` standing edge fixtures) so table ringing and hand contact settle cleanly below the automatic stationarity threshold (`|ω_std| <= 0.50 dps`, `|a_std| <= 0.045 m/s²`, `24/24` IMUs valid).
- **Per-Pose Recording Window:** **`10.0 s` (`1,000` frames at `100 Hz`)** per pose:
  - White accel VRW (`~100 µg/√Hz`) averages down to **`~0.032 mg`** (`10×` smaller than `0.38 mg` model fit residual).
  - Keeps stationary gyro drift strictly inside the **`~60 s` minimum BI floor** (`3.67 mdps` on `ride_0011`).
  - Total 6-pose campaign finishes inside **`~90–120 s`**, bounding self-heating temperature drift below `0.5 °C`.

## 3. Guided Six Orthogonal Orientations (`CALIB_POSES_6`)

Execute via the dashboard wizard (`/calib`, served by [eth_imu_dashboard.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/eth_imu_dashboard.py) + [imu_sixpos_wizard.py](file:///media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF/tools/imu_sixpos_wizard.py)):

| Step | Pose ID | Expected $\mathbf{g}_{\mathrm{body}} / g$ | Physical Placement & Unmistakable Landmarks | Settle / Capture |
|---:|---|---|---|---|
| **1** | `POS_Z_POS` | $(0, 0, +1)$ | Lay flat on level desk: **24 IMU chips (`U45..U68`) UP**, white `J1` edge facing you | `2.0 s / 10.0 s` |
| **2** | `NEG_Z_POS` | $(0, 0, -1)$ | Flip **180° upside down** onto M3 corner standoffs (`H1..H4`), **blank copper back UP** | `2.5 s / 10.0 s` |
| **3** | `POS_X_POS` | $(+1, 0, 0)$ | Stand upright on left **`R1` (`U45..U48`) edge** against 90° block, **`+X →` arrow UP** | `2.5 s / 10.0 s` |
| **4** | `NEG_X_POS` | $(-1, 0, 0)$ | Stand upright on right **`R6` (`U65..U68`) edge** against 90° block, **`+X` arrow DOWN** | `2.5 s / 10.0 s` |
| **5** | `POS_Y_POS` | $(0, +1, 0)$ | Stand upright resting safely by **bottom `J1` edge**, **`C4/H1–H2` UP**, **`+Y ↑` arrow UP** | `3.0 s / 10.0 s` |
| **6** | `NEG_Y_POS` | $(0, -1, 0)$ | Invert resting on **top `C4/H1–H2` edge**, **`J1` connector at TOP**, **`+Y` arrow DOWN** | `3.0 s / 10.0 s` |

## 4. Parameter Identifiability & Optional 12-Pose Tilted Extension

- **Why 6 Orthogonal Faces Identify 6 Parameters (`diag_scale_bias`) Only:** On `6` axis-aligned faces (`±e₁, ±e₂, ±e₃`), the Jacobian columns of the 3 cross-axis shear terms (`s_xy, s_xz, s_yz`) in `||A(a_raw - b)|| = g` have rank deficiency (`cond(J) > 10^3` for exact `0°` or `> 10^5` under small `±5°` tilts with noisy cross-coupling). Therefore, **6 orthogonal poses MUST use diagonal scale + bias (`6p`, `cond ≈ 10.0`) or bias-only (`3p`, `cond ≈ 1.0`)**.
- **Optional 12-Pose Extension for Full 9p Affine + Cross-Axis Identification:** Resting the board on a **45° prism/wedge** at `6` intermediate edge orientations (`±X/±Z`, `±Y/±Z`, `±X/±Y`) lowers `upper_tri` Jacobian conditioning from **`> 1,197`** right down to **`cond = 13.86`** (`max SE(scale) <= 0.163%`, `max SE(bias) <= 0.58 mg`).

## 5. Controlled Angular-Motion Protocol for Gyroscope Scale Factor & Cross-Axis Sensitivity

Stationary data (`ride_0008/0011/0013`) identify zero-rate bias, ARW, BI, and thermal drift **ONLY**—never claim gyroscope scale factor calibration without a known physical angular-rate or angular-displacement reference:
1. Mount `GyroUpCard` rigidly on a **precision 1-axis/3-axis rotary table or mechanically indexed manual turn fixture** aligned sequentially with body `+Z`, `+X`, and `+Y`.
2. Execute **bidirectional equal-and-opposite integer revolutions** (`+5` clockwise, `5 s` ZARU dwell, `-5` counterclockwise) or controlled constant angular velocities (`±60, ±180, ±360 dps` within the configured `±500 dps` FSR) for each axis separately.
3. Solve per-IMU scale factor `(1 + s_k) = Δθ_meas,k / (2π · N_turns)` after subtracting interpolated ZARU endpoints, repeating clockwise/counterclockwise pairs to cancel linear thermal drift. Check residual orthogonal cross-axis leakage `(ω_⊥ / ω_∥)` to constrain `G ∈ R^{3×3}`.
