---
trigger: always_on
description: Authoring, formatting, figure, verification, and build rules for the NEU Master's thesis in Tez.tex.
---

# Master's Thesis Authoring Conventions (`My_Master`)

- **Source of truth:** All experimental facts, hardware numbers, simulation metrics, and plots come from verified logs and reports in `/media/ahmedmikatonikpc/MyExternal/Github_Project/NavKF` (specifically `docs/*.md`, `docs/ai-memory/*.md`, and verified `logs/`). Never fabricate, extrapolate, or alter measured data.
- **Template & language:** Keep `latex-template/necmettin.sty` unmodified (`GİRİŞ`, `KAYNAK ARAŞTIRMASI`, `MATERYAL VE YÖNTEM`, `ARAŞTIRMA SONUÇLARI VE TARTIŞMA`, `SONUÇ VE ÖNERİLER`, `KAYNAKLAR`, `Şekil`/`Çizelge`). Write technical content, section titles, tables, and captions (`\caption[Short list title.]{\textmd{Full caption.}}`) in academic **English**.
- **LaTeX safety:** Use pure ASCII + LaTeX math/macros (`$\mu\mathrm{s}$`, `$^{\circ}$`, `\&`, `\_`, `-{}-` inside `\texttt{...}`), fit every table inside `\textwidth` (`\scriptsize`, `\resizebox{\textwidth}{!}{...}` or `>{\raggedright\arraybackslash}p{...}`), and inspect generated images copied to `figures/` before building.
- **Verification build:** After any edit to `Tez.tex` or `references.bib`, run:
  ```bash
  latexmk -pdf -interaction=nonstopmode -synctex=1 -outdir=build Tez.tex
  ```
  Verify `build/Tez.log` has zero errors, zero undefined citations/references, and zero body `Overfull \hbox`.
- **Git hygiene:** Respect `.gitignore` (`build/*` ignored except `!build/*.pdf`). Do not commit, push, pull, merge, or rebase automatically without explicit user approval.
