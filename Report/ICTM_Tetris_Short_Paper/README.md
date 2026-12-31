# ICTM-Tetris journal paper (short version)

- `ICTM_Tetris_Journal_Paper.docx` / `.pdf`: the paper, 27 pages, 63 figures, 16 equations, 5 tables.
- `reports/Revision_Report.docx`: change summary, points to confirm, figure mapping, abbreviations, equation table.
- `manuscript.md`: the text. `figures/originals/`: 53 untouched files from the ZIP of 120 figures, 52 of them used in the paper. `figures/`: eleven other graphs and drawings; `model_top.png` is a redrawn version of Fig_025.
- `spice/`: netlists of both circuit layers, written by `tools/make_spice.py` and run in ngspice 42. LTspice was not run.
- `drawio/`: flowcharts, open them at app.diagrams.net.
- `data/`: results behind the graphs. All fourteen versions: `python -m blocktetris.bench_versions OUT.npz` from the repository root.
- SUMO checks of SITRA Junction: `python -m blocktetris.micro_check OUT.npz` replays the same arrivals and greens with single vehicles, `python -m blocktetris.micro_live OUT.npz` lets all eight controllers decide live (T9 and T10 left out).
- `tools/`: `make_figures.py`, `make_flowcharts.py`, `make_schematics.py`, then `build_document.py BUILD_DIR` and `make_reports.py BUILD_DIR`. `make_figures.py` also draws graphs of earlier paper versions.

Versions 1 to 12 were made for road networks. Here their decision rules were rebuilt for one junction, so versions 4, 5 and 6 are identical.

The corridor, city and RESCO results are from version 13, not from the final version. Of the 333 city signals, 23 are marked in OpenStreetMap and 310 are assumed. No field counts exist.
