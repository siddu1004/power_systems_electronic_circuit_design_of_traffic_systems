# SUMO driven from MATLAB or Octave

Every second: SUMO moves the vehicles, `sumo_bridge.py` counts them, the `.m` controller decides, and the signals are set.

- Needs `pip install eclipse-sumo==1.29.0.1 libsumo==1.29.0.1 sumolib==1.29.0 numpy`. In MATLAB, select that Python with `pyenv`.
- `test_general_controller(201)`: the general controller must equal the original one in all 14 tests.
- `run_two_way_sitra(201:210)`: two-way SITRA Junction. **The demand in `sitra_two_way_demand.csv` is assumed.** Replace it with a count.
- `run_resco('/path/to/RESCO')`: the eight public maps (clone github.com/Pi-Star-Lab/RESCO).
- Tested in Octave. The MATLAB branch of `sumo_link.m` still has to be tested.
- Differences from the original controller: no police; whole vehicles may stand still at red, so an unchanged reading counts as a frozen camera only while vehicles are counted in; up to 4 vehicles per second may leave a movement with several lanes; 3 s amber plus 2 s all red.
