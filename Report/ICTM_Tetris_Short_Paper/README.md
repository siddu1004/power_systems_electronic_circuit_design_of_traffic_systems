# ICTM-Tetris journal paper (short version)

- `ICTM_Tetris_Journal_Paper.docx` / `.pdf`: the paper, 30 pages, 115 figures, 4 tables.
- `manuscript.md`: the text. `figures/`: every graph as a separate PNG.
- `drawio/`: flowcharts, open them at app.diagrams.net.
- `data/`: results behind the graphs. All fourteen versions: `python -m blocktetris.bench_versions OUT.npz` from the repository root.
- SUMO checks of SITRA Junction: `python -m blocktetris.micro_check OUT.npz` replays the same arrivals and greens with single vehicles, `python -m blocktetris.micro_live OUT.npz` lets all eight controllers decide live (T9 and T10 left out).
- `real_traffic.png` and `real_power.png` are the original Simscape diagrams from `Results/S5_physical/`, only enlarged. The voltage graphs use `S5_physical_results.mat` (SITRA MPC, T6).
- `tools/`: `make_figures.py`, `make_flowcharts.py`, `make_schematics.py`, then `build_document.py BUILD_DIR`.

Versions 1 to 12 were made for road networks. Here their decision rules were rebuilt for one junction, so versions 4, 5 and 6 are identical.

The corridor, city and RESCO results are from version 13, not from the final version. Of the 333 city signals, 23 are marked in OpenStreetMap and 310 are assumed. No field counts exist.
