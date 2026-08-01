# Thesis Project Layout

This folder is organized as a LaTeX thesis project.

## Edit Here

- `Tez.tex` - main thesis source file. Edit your thesis text here.
- `figures/` - thesis figures/images used by `Tez.tex`.

## Folders

- `.vscode/` - VS Code LaTeX Workshop settings.
- `build/` - generated LaTeX build output. The current PDF is `build/Tez.pdf`.
- `latex-template/` - template/support files. You usually do not need to edit this.

## Template Files

Inside `latex-template/`:

- `necmettin.sty` - Necmettin Erbakan University thesis style file.
- `sample_biblio.bib` - bibliography database.
- `apaturk.bst` - bibliography style.
- `logo.pdf` - logo used by the thesis style.
- `dictionaries/` - Turkish dictionary files for editor spell checking.
- `template-docs/NEÜ/` - original university Word template/instruction files.
- `archive/` - old output, unused template assets, and system-generated files.

## Build

VS Code uses this recipe from `.vscode/settings.json`:

```bash
latexmk -pdf -interaction=nonstopmode -synctex=1 -outdir=build Tez.tex
```

The generated PDF is:

```text
build/Tez.pdf
```
