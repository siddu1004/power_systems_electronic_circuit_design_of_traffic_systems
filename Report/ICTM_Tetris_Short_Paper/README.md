# ICTM-Tetris journal paper (short version)

- `ICTM_Tetris_Journal_Paper.docx` / `.pdf`: the paper, 22 pages, 71 figures, 4 tables.
- `manuscript.md`: the text. `figures/`: every graph as a separate PNG.
- `drawio/`: flowcharts, open them at app.diagrams.net.
- `data/`: results behind the graphs. All fourteen versions: `python -m blocktetris.bench_versions OUT.npz` from the repository root.
- `tools/`: `make_figures.py`, `make_flowcharts.py`, `make_schematics.py`, then `build_document.py BUILD_DIR`.

Versions 1 to 12 were made for road networks. Here their decision rules were rebuilt for one junction, so versions 4, 5 and 6 are identical.
