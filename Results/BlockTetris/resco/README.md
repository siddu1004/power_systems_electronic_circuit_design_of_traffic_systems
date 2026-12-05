# ICTM-Tetris on the RESCO benchmark

RESCO (Ault & Sharon, NeurIPS 2021 Datasets & Benchmarks, github.com/Pi-Star-Lab/RESCO v2.0):
8 public SUMO scenarios (real Cologne / Ingolstadt networks + synthetic grids), each map's own
demand file and time window. Metric = RESCO's own: mean (timeLoss + departDelay) per vehicle,
unfinished and undeparted vehicles counted, teleporting off. 5 seeds (grid/avenues: demand files 1-5).

ICTM-Tetris runs **as-is**: no parameter was re-tuned for these maps (out-of-sample).
All controllers run in our harness on the same SUMO 1.28, same phases, 3 s amber + 2 s all-red.

## Mean delay per vehicle [s] (mean ± sd over 5 seeds)

| Map | SUMO-static | Actuated | MaxPressure | ICTM-Tetris | ICTM-Tetris rank |
|---|---|---|---|---|---|
| Cologne Single | 69.8 ± 2.1 | 30.2 ± 1.6 | 29.2 ± 0.5 | 32.3 ± 1.3 | 3 |
| Cologne Corridor | 36.8 ± 0.7 | 35.3 ± 1.4 | 33.8 ± 21.1 | 25.9 ± 2.4 | 1 |
| Cologne Region | 48.8 ± 1.4 | 42.5 ± 2.9 | 25.8 ± 0.8 | 25.8 ± 1.4 | 2 |
| Ingolstadt Single | 29.5 ± 0.8 | 18.7 ± 0.7 | 16.7 ± 0.9 | 15.2 ± 0.7 | 1 |
| Ingolstadt Corridor | 82.9 ± 2.4 | 33.3 ± 0.5 | 53.3 ± 24.7 | 54.2 ± 24.1 | 3 |
| Ingolstadt Region | 152.8 ± 23.4 | 95.9 ± 26.3 | 238.7 ± 150.2 | 111.2 ± 83.7 | 2 |
| 4x4 Grid | 91.4 ± 0.9 | 69.0 ± 1.0 | 57.1 ± 0.5 | 24.8 ± 1.9 | 1 |
| 4x4 Avenues | 1470.6 ± 4.1 | 780.4 ± 27.1 | 882.1 ± 7.1 | 706.9 ± 13.9 | 1 |

ICTM-Tetris: best on 4 maps (Cologne Corridor, Ingolstadt Single, 4x4 Grid, 4x4 Avenues),
tied best on Cologne Region, behind on 3 (Cologne Single -10 %, Ingolstadt Corridor and Region,
where SUMO's actuated control is best).

## Things to know (honest record)
* Sensor fix (2 Dec): the first run counted only vehicles on a signal's own approach lane. On
  Ingolstadt several approach lanes are ~1 m long, the queue stands upstream inside a priority
  junction, our MaxPressure and ICTM-Tetris saw zero and never served it (permanent deadlock, no
  teleport). A stop-line camera sees 60 m back whatever the SUMO edge split, so the view now
  continues upstream (Runner.build_ext_view, RESCO only). The first run is kept:
  results_lane_only_sensor.json.
* RESCO's own v2 FIXED / MAXPRESSURE code could not be used as reference: on SUMO 1.28 its
  MaxPressure holds one phase all hour (its 8 phase pairs index the map's tlLogic phases directly)
  and FIXED wrote no metrics. Our baselines are therefore our own implementations.
* RESCO's published figure (delays.png, older SUMO) reads approx. MaxPressure: Cologne Single ~29,
  Corridor ~92, Region ~22; Ingolstadt Single ~28, Corridor ~80, Region ~76; grid ~34; avenues ~820.
  Our MaxPressure matches on Cologne Single/Region, differs elsewhere (decision interval and phase
  sets differ), so cross-paper comparisons are context only.
* Signal-off in light traffic (v10) darkened German junctions for a large share of the hour; it
  helped on Ingolstadt Corridor but hurts elsewhere (see the "(no signal-off)" columns in results.json).

Reproduce: `python -m blocktetris.resco_benchmark --resco <RESCO clone> --seeds 5`
