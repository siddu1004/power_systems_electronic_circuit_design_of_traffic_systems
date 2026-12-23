# Note on the SITRA run

The first SITRA run was faulty: the block `03_MPC_Controller` in `SITRA_S2_test_ControllerCompare.slx` is a placeholder with a constant output, so B1 stayed green for all 601 samples (average queue 36.33 veh). It is kept as `SITRA_Integrated_FAULTY_constant_phase.mat`. Do not quote it.

On 23 December 2026 the run was repeated in MATLAB R2026a with the recorded SITRA MPC signals, as for the other four controllers: average queue 8.0298 veh, peak 15.21 veh, all checks passed (`rerun_log.txt`, `SITRA_T6_rerun_timeseries.csv`). The queues equal the recorded reference to within 4e-14 veh and all gates are identical. The run replays recorded decisions; the MPC is not solved inside Simulink.
