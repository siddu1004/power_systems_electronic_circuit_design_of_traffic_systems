# Stage 11. Back to the SITRA bench: v13, v14 and the final version

**What we wanted.** To bring everything learned in the city back to the junction where we started, in MATLAB.

**What happened.** {F:ladder} shows the progress. The junction core of v3 averages 29.1 s over the fourteen tests. Version 13 brings it to 27.9 s. But one test became worse: in T4, v13 needs 98.7 s and v3 only 97.4 s ({F:vers}). A more complex controller is not better everywhere.

FIG ladder stage_11 mean_delay :: Mean delay over T1 to T14 from the v3 core to the final version, on tuning and unseen seeds. The axis starts at 24 s; the dashed line is the best rival.

FIG vers stage_11 delay_of :: Delay of every Tetris version in every test. Bold: best version in the row.

**v14: a controller that learns the time.** Version 14 adds three pieces of mathematics. Arrivals are forecast with Holt's level $\ell$ and trend $\beta$ [@holt2004]; the arrivals expected in the next $h$ seconds are {E:holt}:

EQ holt :: A(h)=\ell\,h+\beta\,\frac{h(h+1)}{2}

At the maximum green, the junction computes the time still needed to clear, {E:clr}, and extends the green by up to 50 % if that is enough and nobody else has waited more than 90 s:

EQ clr :: T_c=\frac{q}{s-\lambda}

Finally, the camera noise $\hat R$ is learned from the errors of the junction's own predictions [@mehra1970]. With the arrival noise $Q$, the trust in the camera is {E:gain}:

EQ gain :: K=\frac{\sqrt{Q^2+4Q\hat R}-Q}{2\hat R},\qquad 0.15\le K\le 0.6

A clean camera keeps its weight; a noisy one is trusted about four times less. On average v14 gains little (27.66 s), but in the noise test T13 it goes from 19.2 to 17.3 s on unseen seeds. We also tried two more uses of the forecast, placing pieces on predicted queues and holding a green for a predicted vehicle. Neither helped, and both were dropped.

**The final version.** Before writing, we searched the literature again and added three more rivals: self-organising lights (SOTL) [@gershenson2005sotl], a cyclic Max-Pressure and a capacity-aware back-pressure [@gregoire2015capacity]. SOTL turned out to be a strong rival, almost equal to Actuated. We then adjusted two settings on the tuning seeds: the maximum green from 40 to 50 s, and the level at which a stack counts as empty. The same 50 s limit was given to Actuated, to keep the comparison fair. The final average is 26.8 s. This last step made T6 slightly worse (14.8 against 14.4 s) and T4 worse by 0.3 s on the tuning seeds.

{F:fabl} shows what each part is worth on this bench. The adaptive minimum green is worth more than a second; most other parts are worth almost nothing *here*, because one junction with clean lanes does not need them. They were built for the city.

FIG fabl stage_11 what_each :: What each part of the final controller is worth on the SITRA bench: extra delay when it is switched off.

**What we learned.** Progress near the end is slow: fourteen versions of work brought the last two seconds.

# Stage 12. The fourteen tests, one by one

This stage shows every test in the same way. The first figure has the queues of all eight controllers, then the branch queues and greens of ICTM-Tetris in one run. The second has the delay of all controllers and the progress of the Tetris versions. The table under each test gives the exact numbers. In every test ICTM-Tetris has the lowest mean delay; the text says where it is *not* the best in other measures.

## T1. Low demand (0.15 veh/s)

**The question.** Is the controller efficient when almost nobody is there? {F:q1} shows short queues for everyone. ICTM-Tetris leaves an empty road at once, while Cycle MP keeps running its full cycle for empty roads. {F:d1} shows a clear lead, in ten of ten unseen seeds, and steady progress from version to version.

TEST 1

## T2. Moderate demand (0.25 veh/s)

**The question.** Does it stay stable on an ordinary day? In {F:q2} the queue stays below seven vehicles. {F:d2} shows that most of the gain came with v13 and with the final settings.

TEST 2

## T3. High demand (0.35 veh/s)

**The question.** What happens close to capacity? This is the test that the first port of v3 lost. In {F:q3} the eight controllers split into two groups: Actuated, SOTL and ICTM-Tetris below, all others above. The lead over SOTL in {F:d3} is small, about one second, and SOTL serves one vehicle more (299 against 298).

TEST 3

## T4. Oversaturated demand (0.50 veh/s)

**The question.** What if more traffic arrives than any signal can serve? Every queue in {F:q4} grows until the end. No controller can solve this test; the level of service is F for all of them. ICTM-Tetris grows most slowly. {F:d4} shows an honest weakness: on unseen seeds the old v3 core is still slightly better than every later version.

TEST 4

## T5. Step demand

**The question.** Can it follow a change of demand from 0.15 to 0.35 and back to 0.25 veh/s? {F:q5} shows the lowest peak and the smallest excess queue. It returned to its event-free level in four of five runs, and the mean recovery time is longer than that of SITRA MPC. {F:d5} gives the delay.

TEST 5

## T6. Surge on B1, fixed arrivals

**The question.** This is the very first test of Stage 3, now with eight controllers. The peak of 15.2 vehicles in the total queue that started this project is history: {F:q6} shows the B1–B3 queue staying near ten. But the final version is slightly worse than v14 here ({F:d6}), and Cycle MP recovers faster (47 against 80 s).

TEST 6

## T7. Surge on B1, random arrivals

**The question.** Does the T6 result survive randomness? {F:q7} and {F:d7} say yes, with the smallest excess queue of all and a lead in ten of ten unseen seeds. SOTL recovers a little faster.

TEST 7

## T8. Congested start

**The question.** The junction starts with 50 vehicles waiting. How fast can it dig itself out? ICTM-Tetris, SOTL and Actuated empty the junction almost together in {F:q8}. ICTM-Tetris has the lowest delay ({F:d8}), but SOTL is first back to normal (374 against 428 s) and has the smaller excess queue.

TEST 8

## T9. Incident on B1

**The question.** Half of the B1 capacity disappears for 200 s. {F:q9} shows almost no effect on ICTM-Tetris, because it measures the slower discharge and gives B1 more time. It has the smallest excess queue. Its lead is shown in {F:d9}. Cycle MP and SOTL recover a few seconds earlier.

TEST 9

## T10. Blocked exit on B4

**The question.** The exit loses 80 % of its capacity, so no green can help. In {F:q10} the exit queue rises to its limit, and all approaches must wait. Capacity-aware back-pressure, which was designed for full roads, holds back too long here. ICTM-Tetris has the lowest delay ({F:d10}), but SOTL recovers faster and Cycle MP has the smaller excess queue.

TEST 10

## T11. Platoons on B2

**The question.** Eight vehicles arrive together every 60 s, as from an upstream signal. The steps are visible in {F:q11}. ICTM-Tetris returned to normal in all five runs. SOTL has the smaller excess queue, and Actuated the shorter recovery time. {F:d11} shows the largest late improvement: two seconds came only with the final settings.

TEST 11

## T12. Stuck camera on B1

**The question.** The B1 camera shows an old number for 300 s. This is where trust matters. SOTL, second best in most tests, believes the camera and collapses ({F:q12}). ICTM-Tetris notices that the number does not change while vehicles pass, stops trusting it and counts instead. {F:d12} shows its largest relative lead. Remember Stage 8: v3 could not prove a gain in this test. The final version leads in eight of ten unseen seeds.

TEST 12

## T13. Noisy camera

**The question.** Every reading is wrong by about two vehicles. This is the only test that our first controller had won. {F:q13} shows ICTM-Tetris with short queues in spite of the noise, and the step from v13 to v14 in {F:d13} is the camera-noise learning of {E:gain}. Its excess queue is not the smallest: controllers that do not use the camera, such as Webster, lose nothing to noise.

TEST 13

## T14. Signal lamp off on B3

**The question.** The B3 signal is dark for 60 s. ICTM-Tetris sees that a green passes no vehicle, moves on, and returns to B3 when it works again, as the long B3 green after the event in {F:q14} shows. It has the fastest recovery and the smallest excess queue of all eight. {F:d14} gives the delay.

TEST 14

# Stage 13. The final run: eight controllers and the hardware

**What we wanted.** One complete, final comparison with everything frozen.

**Delay.** {F:ft} and {F:fu} are the main result of the project. ICTM-Tetris has the lowest mean delay in all fourteen tests on both sets of seeds. {F:box} shows the spread. The lead is not present in every single run: over the unseen seeds it is best in 117 of 131 runs.

FIG ft stage_13 final_result_mean_delay_of_eight_controllers_in_all_fourteen_tests_on_tuning :: Final result on the tuning seeds: mean delay of eight controllers in all fourteen tests.

FIG fu stage_13 final_result_mean_delay_of_eight_controllers_in_all_fourteen_tests_on_unseen :: Final result on the unseen seeds.

FIG box stage_13 spread :: Spread of the delay over ten unseen seeds for every controller and test. T6 has fixed arrivals and is not shown.

**Recovery.** {F:frec} and {F:fexc} are the other side. For the time to recover, ICTM-Tetris is first only in T14. For the excess queue it is first in T5, T7, T9 and T14. A controller that keeps its normal queues very low has a stricter target to return to, but we report the numbers as they are.

FIG frec stage_13 recovery :: Recovery time of eight controllers in T5 to T14 (mean of the runs that recovered).

FIG fexc stage_13 excess :: Excess queue of eight controllers in T5 to T14.

**The circuit.** All eight controllers drove the Simscape circuit in eight tests, 64 runs in total. The largest error is 8.7 µV ({F:f64}). {F:fv6} and {F:fv9} show the capacitor voltages of all branches in the surge and in the incident.

FIG f64 stage_13 sixty_four :: Largest voltage error in the 64 Simscape runs, in microvolts. T11 is higher because its platoons arrive as sudden bursts of charge.

FIG fv6 stage_13 capacitor_voltages_of_all_four_branches_for_eight_controllers_in_T6 :: Capacitor voltages of all four branches for eight controllers in the B1 surge (T6).

FIG fv9 stage_13 capacitor_voltages_of_all_four_branches_for_eight_controllers_in_T9 :: Capacitor voltages of all four branches for eight controllers in the B1 incident (T9).

{F:fic} looks inside the circuit under ICTM-Tetris, and {F:feff} compares the electrical effort. ICTM-Tetris has the lowest peak voltage (10.1 V) and the lowest peak energy (27 J, against 77 J for SITRA MPC). The price is the highest number of switching events, 96, against 57 to 91 for the others. The loss in the MOSFETs hardly changes.

FIG fic stage_13 ictm_tetris_in :: Inside the circuit under ICTM-Tetris in the surge test T6: voltages, discharge currents and stored energy.

FIG feff stage_13 electrical_effort :: Electrical effort of eight controllers in the surge test: peak voltage, peak stored energy, switching events and conduction loss.

{F:fsen} shows that a four times larger capacitor resistance or a cabinet at 50 °C does not endanger the design.

FIG fsen stage_13 sensitivity :: Sensitivity to capacitor ageing and to cabinet temperature with ICTM-Tetris.

# What the journey taught us

| What went wrong | What we did | What it gave us |
|---|---|---|
| Our first controller lost to Actuated in 13 of 14 tests | Asked why instead of hiding it | The idea of leaving a green early |
| Tetris v1 gridlocked on a normal day | Listed eleven holes and tested each | v2, 46 % below fixed time on a normal day |
| v2 collapsed at overload | Found that 37 % of time was lost in changes | v3, decisions by discharge current |
| v3 lost T3 in its first MATLAB port | Removed needless changes | First win over Actuated |
| The gain of v4 was overstated | Repeated the test on unseen seeds | A smaller, true claim |
| Map travel time doubled the delay on a closed road | Kept it only as a flag | The 60 m camera estimator |
| The lead in our own twin was not real | Moved to SUMO | A lead of 13 to 16 % that we can defend |
| v8 and v9 made things worse | Rejected them | v12 and v13 |
| A Simulink check passed a wrong run | Looked at the queues, not only at the check | A better check |

: What went wrong, what we did about it and what it gave us.

# Limitations

1. All results are simulations. Nothing has been tested on the street.
2. Demand, turning shares and saturation flows are assumed. Field counts at SITRA Junction are the most important next step; Indian practice gives a method for this [@indohcm2017].
3. The SITRA bench is a fluid model with one lane group per approach. It has no pedestrians and no start-up loss.
4. The final settings were chosen on the tuning seeds of the same fourteen tests. The unseen seeds are new arrivals, not new tests.
5. Part of the gain on the SUMO corridor comes from police officers, whom the rivals do not have. Without them the lead over Max-Pressure at peak demand is 7 %.
6. The SCOOT-like and SCATS-like rivals are simplified versions.
7. In the Coimbatore maps most signal positions are inferred, because OpenStreetMap marks only a few.
8. There is no mathematical proof of stability, unlike for Max-Pressure [@varaiya2013maxpressure].

# Conclusion

We started with a dictionary between traffic and circuits and a first controller that lost. Fourteen tests, fourteen versions and several wrong turns later, ICTM-Tetris has the lowest mean delay in all fourteen tests on the bench where the first controller had failed, 38 % below it on both sets of seeds. An independent simulator confirms a smaller but clear lead on the real streets of Coimbatore, and the circuit follows the traffic within microvolts. The failures are part of the result, because each version exists only because the one before it broke. The next step is the road itself: count the vehicles at SITRA Junction, repeat the fourteen tests with real numbers, and then run a pilot.

# Data and reproduction

All code, results and figures are in the project repository. The fourteen tests were run again for this paper; the delays of ICTM-Tetris agree with the stored final results within 0.0005 s in every test. The scripts in `Report/ICTM_Tetris_Evolution_Journal/tools` redraw every figure from stored data. Map data © OpenStreetMap contributors (ODbL).

# References

::: {#refs}
:::
