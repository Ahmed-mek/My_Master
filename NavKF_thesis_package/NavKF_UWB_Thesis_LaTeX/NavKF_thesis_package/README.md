# NavKF UWB thesis integration package

## Contents
- `NavKF_UWB_results.tex`: standalone English LaTeX source, covering development and experiments through 9 December 2026.
- `figures/`: nine newly drawn figures (vector PDF plus PNG copies) and four original installation photographs. The charts are based on reported aggregate statistics, not raw time series.
- `NavKF_UWB_results.pdf`: compiled reading preview.

Build from this folder with `latexmk -pdf NavKF_UWB_results.tex` (or run `pdflatex` twice).

## Instruction for Antigravity

Read this package in full and use the material to improve the existing thesis at `/media/ahmedmikatonikpc/MyExternal/Github_Project/My_Master/Tez.tex`. Do not replace the entire thesis. Inspect existing chapter structure, labels, bibliography and prior Section 4.8, and integrate the relevant English technical content in the existing structure. Copy figures with unique descriptive names; check original NavKF raw data, experiment JSON summaries and plots using the evidence manifest in the LaTeX appendix. Prefer original experiment plots for time series, histograms and spatial scatter, and retain the aggregate figures where they improve comparison. Do not duplicate existing figures or sections. Preserve exact numerical provenance and distinguish pre-modification photos, provisional tape-derived geometry, in-sample results, and independent validation. Do not claim calibrated absolute accuracy or dynamic validation. Recompute and reconcile any source discrepancies explicitly. Add verified scholarly/vendor citations using the thesis bibliography only when they support the claim. Do not modify firmware, radio configuration or existing experimental recordings. Compile the existing thesis with latexmk, check references and report all changes.

## Evidence limitation
The source package was prepared from the supplied project reports and photographs, not from direct access to the NavKF filesystem. The original raw-log plots remain in the user's repository; their reported locations are listed in the LaTeX appendix. No synthetic raw measurements are included.
