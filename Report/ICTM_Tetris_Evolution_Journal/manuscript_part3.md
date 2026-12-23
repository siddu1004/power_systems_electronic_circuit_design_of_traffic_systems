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

# All versions side by side

Stages 7 to 11 told the story one version at a time. This chapter puts all of them together. The versions were judged on different test beds, so a delay may be compared only inside one panel of {F:vall}, not between panels.

FIG vall stage_11b every_version :: Every version on the test bed where it was judged. Grey: the yardstick. Red: a version that failed or lost there. The twin results in (d) flatter Tetris, as Stage 10 explains.

| Version | What was new | Result where it was judged | Verdict |
|---|---|---|---|
| v1 | Vehicles as blocks, greens as pieces | 640 s against 205 s for a fixed signal | Failed: gridlock |
| v2 | Eleven repairs | 110 s on the same day; collapses at 2.3 times demand | Kept, then replaced |
| v3 | Decides by discharge current, fewer changes | 379 s against 718 s for v2 at overload | Kept: still the core today |
| v4 | Kalman filter, looks three roads ahead | 33 % less delay on closed roads, no clear gain on normal days | Kept |
| v5 | Rebuilds the queue of a blind junction | Close to or better than a fixed plan | Kept |
| v6 | Works with real 60 m cameras | 387 s against 465 s for v5 with the same real cameras | Kept |
| v7, v7-final | Special mode, 120 s promise, police | 219 s in the twin; only 5 to 8 % ahead in SUMO | Kept |
| v8 | Back-pressure | Won on three seeds, lost on new ones | Rejected as default |
| v9 | Dynamic green, rerouting | 514 s, worse than Max-Pressure (498 s) | Dynamic green rejected |
| v10 | Self-adjusting minimum green | 500 s, level with Max-Pressure | Idea kept |
| v11 | Everything together | 504 s | Replaced |
| v12, v12b | v11 without dynamic green; learns the discharge | 476 and 475 s | Kept |
| v13 | Best parts of v3 to v12 | 445 s; 433 s with blocked-lane tracing | City version of ICTM-Tetris |
| v14 | Learns arrivals and camera noise | 27.7 s on the SITRA bench (v13: 27.9 s) | Kept |
| Final | Longer maximum green, lower empty limit | 26.8 s; first in all fourteen tests | Final |

: All versions of Tetris, with the result that decided their fate.

{F:vtr} shows the versions in four tests, together with SITRA MPC. The largest step is from SITRA MPC to the v3 core. After that every version adds a little, and in a single moment the curves cross. In T11 the versions before the final one are almost equal, and v14 is even 0.1 s behind v13.

FIG vtr stage_11b queue_of :: Queue on the three approaches under SITRA MPC and four Tetris versions in four tests (mean of five seeds, smoothed over 15 s). The numbers are mean delays on the tuning seeds. Shaded: the event.

**What we learned.** More versions did not always mean better versions. Of the ideas we tried, back-pressure, dynamic green, travel time as a queue and placing pieces on forecast queues were all rejected by a test.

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

# Stage 14. What we finally developed: ICTM-Tetris

**What it is.** The final ICTM-Tetris is one controller made from the parts that survived. {F:arch} shows what it does every second, from the camera to the MOSFET gate.

FIG arch stage_14 how_the_final :: How the final ICTM-Tetris works every second. Blue: inputs. Green: estimate and learn. Yellow: decide. Red: safety rules. Purple: the hardware.

1. **Estimate.** It counts vehicles in and out and corrects the result with the camera, using the trust of {E:gain}. A camera that repeats the same value for 8 s while vehicles move is ignored.
2. **Learn.** It learns the arrivals ({E:holt}), the camera noise and how fast each approach really empties.
3. **Decide.** It scores each approach by its weighted queue, its waiting time, its discharge current and the room on the exit road, and serves the best one.
4. **Stay safe.** A vehicle waiting over 120 s is next. An exit that is 80 % full raises the alarm. A green without flow for 3 s ends, which also catches a dark lamp.
5. **Switch.** The decision drives the MOSFET gates with 5 µs of dead time.

| Setting | Final value | Came from |
|---|---|---|
| Minimum green | 10 s, shrinks to 7 s if wasted | v3, v10 |
| Maximum green | 50 s, up to 75 s if the queue will clear | final, v14 |
| Yellow | 3 s | SITRA MPC |
| Longest wait before being next | 120 s | v7-final |
| Exit alarm | on at 80 %, off at 60 % | v2 |
| Frozen camera | same value for 8 s | v3 |
| Trust in the camera | 0.15 to 0.6, learned | v14 |
| Weight of a car | 0.4 | v1 |

: The main settings of the final controller and the version that gave each of them.

**The final outputs.** {F:fout} and the table below collect the results in one place.

FIG fout stage_14 final_outputs :: Final outputs on unseen seeds. (a) The fourteen tests on the SITRA bench. (b) The SUMO corridor at peak demand, with and without police officers. (c) The SUMO full city. (d) The public RESCO networks, against the best rival on each; negative is better for ICTM-Tetris.

| Where | ICTM-Tetris | Best rival | Against SITRA MPC |
|---|---|---|---|
| Fourteen tests, tuning seeds | 26.8 s | SOTL, 32.0 s | −38 % |
| Fourteen tests, unseen seeds | 26.2 s | Actuated, 30.9 s | −38 % |
| SUMO corridor, peak | 423 s (452 s without police) | Max-Pressure, 487 s | −37 % |
| SUMO corridor, heavy | 785 s (807 s without police) | Actuated, 878 s | −24 % |
| SUMO full city | 283 s | Actuated, 417 s | −37 % |
| RESCO, eight networks | best on four | best on three, level on one | not tested |
| Simscape circuit, 64 runs | largest error 8.7 µV | same circuit for all | same circuit |

: The final outputs of ICTM-Tetris.

**Read this table fairly.** The bench rows use the final version. The SUMO and RESCO rows use the city version, v13. The learning of v14 and the last change of settings were tested only on the SITRA bench, and running them in SUMO is still to be done. The complete outputs of the final version are the figures of Stages 12 and 13.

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
