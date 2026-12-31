# Two-way SITRA and RESCO results (Octave + SUMO 1.29)

Controllers run second by second in the `.m` files of `sumo_matlab/`. No setting was tuned on these networks. 800 runs, none failed. Queue counts balance exactly in every run.

## Two-way SITRA Junction (demand assumed, 30 minutes, seeds 201-210, 6 cases)
Mean delay in seconds:

| | Webster | Actuated | MaxPressure | ICTM-Tetris | ICTM-Tetris, planned greens |
|---|---|---|---|---|---|
| Plan A, one road at a time | 60.0 | 59.0 | 72.9 | 48.9 | 46.7 |
| Plan B, opposite roads together | 38.9 | 40.0 | 29.7 | 29.7 | 27.5 |

- The phase plan matters more than the controller: plan B is lower for every controller.
- In plan B, ICTM-Tetris only ties with MaxPressure (lower in 28 of 60 runs).
- The planned-green setting (already an option in the original controller) is lower than MaxPressure in 57 of 60 runs, by 2.3 s. Both settings were run on the same seeds, so this choice must be confirmed on new seeds.
- In plan A at high demand, Webster (73.9 s) beats ICTM-Tetris (83.3 s) and planned greens (80.9 s).
- In plan B some vehicles waited up to 216 s with ICTM-Tetris, more than with Actuated (178 s).

## RESCO (seeds 1-5, median delay in seconds)

| Map | Fixed | Actuated | MaxPressure | ICTM-Tetris | Planned greens | ICTM-Tetris against the best other |
|---|---|---|---|---|---|---|
| cologne1 | 70.0 | 30.3 | 22.0 | 21.8 | 21.4 | tie (1% lower) |
| cologne3 | 36.6 | 36.1 | 20.7 | 24.3 | 21.5 | 17% higher |
| cologne8 | 49.3 | 42.0 | 23.5 | 19.9 | 20.3 | 15% lower |
| ingolstadt1 | 29.4 | 19.0 | 14.6 | 15.0 | 14.3 | tie (3% higher) |
| ingolstadt7 | 82.6 | 33.1 | 31.3 | 32.0 | 29.1 | tie (2% higher) |
| ingolstadt21 | 144.1 | 79.9 | 281.0 | 101.2 | 96.1 | 27% higher |
| grid4x4 | 91.8 | 69.3 | 55.8 | 36.8 | 38.6 | 34% lower |
| arterial4x4 | 1471.1 | 767.5 | 1245.0 | 666.9 | 673.2 | 13% lower |

- The fixed and actuated means equal the stored Python results on all eight maps. This checks the SUMO connection.
- Medians are used because single runs gridlock: MaxPressure on cologne3 took 754 s in seed 4 and about 21 s in the others. Planned greens gridlocked twice on ingolstadt21 (327 and 375 s).
- MaxPressure and ICTM-Tetris differ from the stored version 13 results. The controllers here see exact queues (no camera noise), count queues per movement and have no network-wide rules. On grid4x4 version 13 was better (24.8 s mean, here 37.1 s). Do not mix the two sets.
- Two green pairs that SUMO marks as conflicting come from the public ingolstadt7 and ingolstadt21 signal programs themselves.
