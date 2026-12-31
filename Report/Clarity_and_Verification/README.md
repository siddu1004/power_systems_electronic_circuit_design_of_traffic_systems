# Clarity and verification: first checks

| File | What it does |
|---|---|
| `tools/verify_equations.m` | Compares Eq. (1)-(5) and (9)-(16) of the paper with the controller code in all 14 tests (MATLAB or Octave) |
| `data/equation_check.csv` | Its result for seed 201 |
| `tools/dc_source_test.py` | Runs the power path with 230 V AC and with a 48 V DC source in ngspice |
| `spice/layer_b_dc_source.cir`, `data/dc_source_test.npz` | The DC netlist and both results |

Eq. (6) is checked in the ngspice test. Eq. (7) and (8) are not checked independently yet.
The remaining work is described in `../ANTIGRAVITY_PROMPT_two_way_sumo_resco_matlab.md`.
