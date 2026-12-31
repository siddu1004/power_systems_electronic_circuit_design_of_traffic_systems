# Archived Invalid Results (`sumo_bridge_ml.py` / `ictm_general_ml.m`)

These files were produced by the superseded `sumo_bridge_ml.py` + `ictm_general_ml.m` pipeline and are kept strictly for traceability. Do not cite them.

## Why they were replaced
1. `ictm_general_ml.m` used `frozenQ = 0.5`, which triggered false frozen-camera detections on integer SUMO queues standing still at red.
2. `run_resco_matlab.m` and `run_sumo_corridor_city.m` grouped each controlled link as its own lane-movement (`exitOf = 1:nL`, `satFlow = 1`) instead of movement-grouped 60 m queues.
3. The Coimbatore 333-signal city `ICTMTetris` run hit a 300 s timeout at step 2009 / 5400.

## Replacement pipeline
All live SUMO results (two-way SITRA, RESCO 8 maps, Peelamedu corridor, and Coimbatore city) now use the single unified pipeline:
- `sumo_matlab/sumo_bridge.py` (movement-grouped 60 m queues, exact queue conservation, exact SUMO flags)
- `sumo_matlab/sumo_run.m`
- `sumo_matlab/ictm_general.m` (`frozenQ = Inf` for SUMO)
- `sumo_matlab/simple_controllers.m` (`Webster`, `Actuated`, `MaxPressure`, `SOTL`)
