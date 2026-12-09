# AGENTS.md — Master's Thesis (`My_Master`)

This repository contains the Necmettin Erbakan University Master's thesis (`Tez.tex`) documenting the `NavKF` multi-IMU + UWB localization research platform (`/media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF`).

## Authoring and Sync Rules
- Follow `.agents/rules/thesis-conventions.md` on every edit.
- Source all hardware metrics, simulation benchmarks, calibration data, and figures exclusively from verified artifacts and logs in `/media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF` (never invent numbers or claim unverified physical calibration/motion accuracy).
- Keep `latex-template/necmettin.sty` unmodified (`GİRİŞ`, `KAYNAK ARAŞTIRMASI`, `MATERYAL VE YÖNTEM`, `ARAŞTIRMA SONUÇLARI VE TARTIŞMA`, `SONUÇ VE ÖNERİLER`, `KAYNAKLAR`, `Şekil`/`Çizelge`), and write technical content, section headings, tables, and captions in academic English.
- Place curated PNG/JPG figures in `figures/` (`fig_*`), visually inspect any newly generated plots, and maintain `references.bib` with verified primary datasheets and literature citations.
- After editing `Tez.tex`, rebuild via `latexmk -pdf -interaction=nonstopmode -synctex=1 -outdir=build Tez.tex` and confirm zero LaTeX errors, zero undefined references/citations, and zero body `Overfull \hbox` warnings.
- `.gitignore` keeps intermediate `build/Tez.*` artifacts untracked while preserving `build/Tez.pdf`. Never automatically commit, push, pull, merge, or rebase without user approval.
