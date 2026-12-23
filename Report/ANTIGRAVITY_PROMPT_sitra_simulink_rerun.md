# Antigravity task: repeat the SITRA MPC run in Simulink (Part D)

Repo: https://github.com/siddu1004/power_systems_electronic_circuit_design_of_traffic_systems
Branch: `ccr-27f50ecb-k5rs69` (pull first, work only on this branch). MATLAB R2026a.

## The problem

In `SITRA_S2_test_ControllerCompare.slx` the subsystem `03_MPC_Controller` is only a placeholder: both inputs end in terminators and a constant (`ActiveDefault` = 1) is the output. So when `SITRA_ControllerSelect = 1`, B1 is green for all 601 samples and B2 and B3 are never served. The other four controllers use recorded signals (From Workspace blocks) and are correct. The old check printed PASS because it never tested whether every approach is served.

## Step 1. Keep the faulty result as evidence

Copy `Results/PartD_Integrated_Validation/SITRA_Integrated.mat` to `SITRA_Integrated_FAULTY_constant_phase.mat` in the same folder. Do NOT change or overwrite anything in `Results/Journal_Final/`.

## Step 2. Feed SITRA from its recorded signals, like the other four

Run once from the repo root, then save the model:

```matlab
m = 'SITRA_S2_test_ControllerCompare'; load_system(m);
for c = {'Active','Gates'}
    k   = c{1};
    new = [m '/FW_SITRA_' k];
    add_block([m '/FW_Webster_' k], new, 'VariableName', [lower(k) '_SITRA']);
    pos = get_param([m '/FW_Webster_' k], 'Position');
    set_param(new, 'Position', pos - [0 60 0 60]);
    if strcmp(k,'Active'), sel = 'Active_Phase_Selector'; else, sel = 'Gate_Selector'; end
    ph = get_param([m '/' sel], 'PortHandles');
    ln = get_param(ph.Inport(2), 'Line');              % input 2 = data port 1 = SITRA
    src = get_param(ln, 'SrcPortHandle');
    delete_line(m, src, ph.Inport(2));                 % remove only this branch
    nh = get_param(new, 'PortHandles');
    add_line(m, nh.Outport(1), ph.Inport(2), 'autorouting', 'on');
end
save_system(m);
```

If a line or a port differs from this, inspect the model and make the same connection by hand. Do not touch the other controllers' wiring.

## Step 3. Edit `run_part_d_integrated.m`

1. After `assignin('base','activeTS',Sref.active);` add:

```matlab
assignin('base','active_SITRA',Sref.active);
assignin('base','gates_SITRA',Sref.gates);
```

2. After the line `gateViolations = sum(sum(G,2)>1);` add:

```matlab
expG = evalin('base',['gates_' name]);                         % recorded gates [t g1 g2 g3]
gateMatch = isequal(round(G(:,1:3)), round(expG(1:size(G,1),2:4)));
servedAll = all(sum(G(:,1:3),1) > 0);                          % every approach gets green
```

3. Store `Results.(name).gateMatch` and `Results.(name).servedAll`, and add both to the `PASS` condition.

## Step 4. Run and compare

Run `run_part_d_integrated`. The SITRA MPC row must give:

| Quantity | Expected | Old faulty value |
|---|---|---|
| Average queue, B1 to B4 | 8.0298 veh | 36.3326 |
| Peak total queue | 15.21 veh | 72.20 |
| Peak branch queue | 12.30 veh | 42.00 |
| Average B4 queue | 1.0718 veh | 0.1662 |
| Green samples B1 / B2 / B3 | 176 / 188 / 113 | 601 / 0 / 0 |

Voltage and current error must be below 1e-8. The other four rows must not change: Webster 10.9250, Actuated 6.0367, MaxPressure 6.4188, ICTMTetris 4.8329.

**These are checks, not targets.** If a number differs, do not adjust or type in anything. Report the real output and stop.

## Step 5. Files to save

- Updated `Results/PartD_Integrated_Validation/` (`SITRA_Integrated.mat`, `PartD_AllControllers.mat`, `PartD_Summary.csv`).
- New plain text file `Results/PartD_Integrated_Validation/SITRA_T6_rerun_timeseries.csv` with columns `t,q1,q2,q3,q4,g1,g2,g3,v1,v2,v3,v4` (601 rows).
- New `Results/PartD_Integrated_Validation/rerun_log.txt` with the full command window output and the MATLAB version.
- Do NOT edit the reports, the README or the paper. That is done afterwards from these files.

## Step 6. Push

Commit the model, the script and the results, push to `ccr-27f50ecb-k5rs69`, and reply with the summary table exactly as MATLAB printed it.
