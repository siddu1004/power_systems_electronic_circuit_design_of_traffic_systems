# The shift. From SITRA MPC to ICTM-Tetris

**Where we stood.** At the end of Stage 6 we had a good circuit, fourteen fair tests and a controller that lost. We had two choices: keep tuning SITRA MPC, or keep the circuit and replace the way it decides. We chose the second.

**Why tuning was not enough.** The weakness was in the design, not in the numbers. SITRA MPC divides a fixed 54 s of green in a 63 s cycle, so an empty road still gets its 12 s in the plan. It believes every camera reading. And it was made for one junction with equal vehicles, while Indian roads mix two-wheelers, autos, cars and buses, and one full road blocks the next junction.

**The new question.** SITRA MPC asks "how do I divide this cycle?". Tetris asks "which piece fits best right now?". {F:shw} shows what changed. The circuit did not change: a queue is still a capacitor voltage and a green is still a closed switch. This is why every old test could judge the new controller. The name follows the aim: ICTM means Intra-City Traffic Management, and Tetris is its core.

FIG shw stage_06b what_changed :: What changed and what stayed when we moved from SITRA MPC to ICTM-Tetris.

**Where the shift led.** {F:shs} runs both controllers through our very first surge. SITRA MPC holds long greens while the other roads wait. The final ICTM-Tetris uses short greens in quiet times and longer ones in the surge, and the mean queue on the three approaches falls from 7.0 to 4.2 vehicles.

FIG shs stage_06b the_same_surge :: The same surge (T6) under SITRA MPC and under the final ICTM-Tetris: queue on the three approaches, and the greens of each controller. Shaded: the surge.

{F:shd} shows the gain in each test: 19 % with a noisy camera, where SITRA MPC was already good, and up to 47 % at high demand. {F:shc} shows that the gain holds outside our own bench, at 24 to 37 % in SUMO.

FIG shd stage_06b delay_of :: Mean delay of SITRA MPC and of the final ICTM-Tetris in all fourteen tests on unseen seeds, with the reduction.

FIG shc stage_06b sitra_mpc_against :: SITRA MPC against ICTM-Tetris from one junction to the whole city. The bench uses the final version on unseen seeds; the SUMO networks use v13 with police officers, also on unseen seeds.

| What we compare | SITRA MPC | Final ICTM-Tetris |
|---|---|---|
| Mean delay, tuning seeds | 43.1 s | 26.8 s |
| Mean delay, unseen seeds | 42.2 s | 26.2 s |
| Tests won against the seven other controllers | 0 of 14 | 14 of 14 |
| Peak stored energy in T6 | 77 J | 27 J |
| Gate switching events in T6 | 91 | 96 |

: Where we started and where we ended.

These numbers are the end of the road. The way there was not straight: the first Tetris was far worse than what it replaced. The next stages tell that story version by version.

# Stage 7. Tetris v1 to v3: a new idea, a gridlock and a repair

**What we wanted.** A controller without a fixed cycle, made for Indian mixed traffic.

**The idea.** Each vehicle is a block with a weight: 0.2 for a two-wheeler, 0.3 for an auto-rickshaw, 0.4 for a car and 0.9 for a bus or truck, in the spirit of passenger-car units [@chandra2003lane]. The blocks waiting for one movement form a stack with level $V_m$ in {E:stack}. The junction repeatedly asks one question: which piece, that is, which set of compatible greens, clears the most?

EQ stack :: V_m=\sum_{k\in\mathrm{queue}(m)} w_k

**v1: the version that failed.** Version 1 followed our written specification exactly, and it gridlocked on a normal day. {F:v1} shows it working for about 40 minutes and then filling without limit. Its mean delay was 640 s against 205 s for a simple fixed 40 s signal. {F:v18} shows that it was the worst controller in all eight scenarios.

FIG v1 stage_07 tetris_v1_gridlocks :: Tetris v1 gridlocks on a normal day while v2 flows: vehicles stored in the network (one seed, five junctions).

FIG v18 stage_07 tetris_v1_and_v2 :: Tetris v1 and v2 against fixed time and Max-Pressure in eight scenarios: delay, largest queue and spill-backs (mean and standard error).

**Eleven holes.** We searched for the reasons one by one instead of tuning numbers.

| Hole in v1 | Repair in v2 |
|---|---|
| The plan is fixed once per green | Re-score all pieces every 5 s |
| A blocked turning lane is invisible | Charge stuck vehicles to the movement that blocks them |
| Exit check too strict | Release as many blocks as fit |
| Discharge time assumed 2 s; truth is 4.2–5.0 s | Learn it on the street, per block class |
| Learning from polluted samples | Drop samples from empty or blocked queues |
| One slow driver ends the green | End only when the stack is low or the exit is blocked |
| Arrivals during green ignored | Include them in the green time |
| 80 % alarm chatters | Latch at 80 %, release at 60 % |
| Ghost readings accepted or real surges rejected | Compare with the last good reading; accept after 4 s |
| Small movements starve | Serve any movement after 150 s |
| Switching treated as free | Require a 15 % better piece |

: The eleven holes found in Tetris v1 and their repairs in v2.

{F:abl} removes the repairs one at a time. Re-scoring during the green matters most: without it the delay goes from 108 to 243 s. Tracing blocked lanes comes second. Four repairs had no measurable effect, and the starvation guard costs a little delay; we kept it for fairness.

FIG abl stage_07 which_of :: Which of the eleven repairs mattered: mean delay when one repair is removed from v2, in three scenarios (four seeds).

{F:tau} shows one repair in detail. Version 1 learns a discharge time that jumps between 5 and 12 s. Version 2 learns one value per block class and stays near the true range.

FIG tau stage_07 how_v1 :: How v1 and v2 learn the discharge time. Grey: true range of 4.2 to 5.0 s per weight unit.

**v2 works.** Its delay is 37 to 46 % below fixed time in all eight scenarios. {F:v2six} shows the queues in six incidents and {F:v2clear} the clearing times. One result went against us: after the blocked exit (S2) the fixed signal clears in 3 minutes and v2 needs 13, although v2 has the lower queue throughout.

FIG v2six stage_07 stored_queue :: Vehicles stored over time in six incidents for fixed time, Max-Pressure and Tetris v2. Shaded: the incident.

FIG v2clear stage_07 minutes_to :: Minutes to clear after each incident. The label gives the number of runs, out of eight, that cleared before the end; runs that did not clear are counted up to the end.

**The pressure wave.** When a road is nearly full, v2 sends an alarm upstream, as a relay does in a power network. {F:wave2} and {F:wave7} show the alarm starting at the blocked exit and reaching the neighbours at half strength. {F:v2j} shows the effect on the five junctions.

FIG wave2 stage_07 pressure_wave_travelling_upstream_from_the_blocked_exit_in_scenario_S2 :: Pressure wave from the blocked east exit in scenario S2. Dashed: start and end of the blockage. C is the centre junction, CN, CE, CS and CW its neighbours.

FIG wave7 stage_07 pressure_wave_travelling_upstream_from_the_blocked_exit_in_scenario_S7 :: Pressure wave in scenario S7, a surge together with a blockage. The alarm is stronger and returns once after the event.

FIG v2j stage_07 queue_at_each :: Queue at each of the five junctions during the east-exit blockage, fixed time against Tetris v2.

**The second failure, and v3.** We then built a larger electrical twin with 16 junctions and raised the demand. At 2.3 times normal demand v2 collapsed ({F:cap}). It changed greens so often that 37 % of the time was lost in yellow and start-up. Version 3 therefore decides by *discharge current*, not by score. The current of a movement is {E:rate}, and the green changes only if another piece can pass more than twice as much:

EQ rate :: r_m=\frac{\ell_m}{\tau}\,\min\!\left(1,\frac{V_m}{V_k}\right)(1-p_e)

where $\ell_m$ is the number of lanes, $\tau$ the learned discharge time, $V_k$ a small knee value and $p_e$ the pressure of the exit road. Version 3 also holds a green for at least 35 s when the junction is saturated, limits entry at the edge of the network [@keyvan2012gating] and lowers the score as the exit fills [@gregoire2015capacity]. The placement score becomes {E:score}, where $f_e$ is the fill of the exit road and $\mathrm{age}_m$ the waiting time:

EQ score :: S_m=\left(V_m+0.01\,\frac{V_m}{0.55}\,\mathrm{age}_m\right)(1-p_e)(1-f_e^2)

FIG cap stage_07 capacity_curve :: Capacity curve of the sixteen-junction grid up to four times normal demand. Max-Pressure and v2 collapse; v3 stays at or above fixed time.

We then broke the grid in 88 ways: every road closed, every exit blocked, every gate surged, every junction slowed. {F:nm1} shows that v3 halves the delay of v2 at overload (379 against 718 s on average).

FIG nm1 stage_07 eighty_eight :: Eighty-eight single faults on the grid, by fault type and demand.

**What we learned.** A good idea with a hole in it is worse than a simple timer. And the enemy at high demand is not the wrong green but too many changes of green.

# Stage 8. Tetris v4 to v7: prediction, blind junctions, real cameras and police

**Back to SITRA first.** The first port of v3 to our fourteen tests lost to Actuated at high demand (57 against 40 s in T3), again because of too many changes. After the repair, with 30 random seeds, v3 is significantly better than Actuated in twelve of thirteen random tests ({F:v330}). The exception is T12, the stuck camera, and it corrected an earlier claim we had made from five seeds.

FIG v330 stage_08 tetris_v3 :: Tetris v3 core against Actuated on the SITRA tests with 30 seeds. Green: the difference is statistically significant (Wilcoxon test [@wilcoxon1945], p < 0.05).

**v4: looking ahead.** Each road gets a Kalman filter [@kalman1960] that combines vehicle counts with noisy camera readings, {E:kf}. Readings that are too far off are rejected.

EQ kf :: \hat z^-=\hat z+c_{\mathrm{in}}-c_{\mathrm{out}},\qquad \hat z=\hat z^-+K\,(y-\hat z^-),\qquad \text{reject if  }\frac{(y-\hat z^-)^2}{S}>9

The controller then looks three roads downstream and acts on the load expected in 120 s. {F:v4} shows lower error and lower delay at heavy overload.

FIG v4 stage_08 v4_kalman :: v4: delay for all faults, delay for closed roads, and queue error.

**Correcting ourselves.** We first reported a general gain for v4. A second check on unseen seeds and an unseen demand pattern ({F:recheck}) showed that the gain is specific to closed roads: 33 % less delay at 2.9 times demand (p = 0.006). On days without faults there is no significant difference.

FIG recheck stage_08 honest :: Second check on unseen seeds: where v4 and v6 really help. The p-value is from the paired Wilcoxon test; the line is a bootstrap interval, so the two can disagree when runs differ strongly.

**v5: blind junctions.** If the cameras of a junction die, its neighbours know what they sent and when it will arrive. {F:v5} shows that rebuilding the queue from the neighbours is far better than holding the last picture, and close to or better than a fixed plan. With four central junctions blind under overload, the fixed plan is still 2 % better.

FIG v5 stage_08 v5_blind :: v5: delay when cameras are dead for 20 minutes at one, two or four junctions.

**v6: real cameras.** Until then the camera saw the whole queue. A real CCTV camera sees about 60 m. {F:v6} shows how much this costs v5 (329 to 465 s) and how much v6 recovers by treating a full picture as "at least this many vehicles". We also tried map travel time as a queue measure. It made a closed road twice as bad (802 s), so we rejected it and use it only as a warning flag.

FIG v6 stage_08 v6_real :: v6: delay at 2.3 times normal demand with ideal cameras, with real 60 m cameras, with the v6 estimator, and with travel time used as a queue (rejected).

**v7: two modes and people.** Version 7 has a normal mode and a special mode for rain, dead cameras and dark signals. The final v7 adds two promises: no movement waits more than 120 s before it is served next, and a police officer is called when a signal is dark or a junction is stuck. These are tested in Stage 9.

**What we learned.** Test the claim again on data you have not seen. Two of our own claims became smaller that way, and the paper became more honest.

# Stage 9. The Coimbatore electrical twin

**What we wanted.** To leave artificial grids and use real streets.

**What we did.** The corridor of {F:corr} was built as an electrical twin and tested in seven events: a normal peak, an accident, monsoon rain, a festival surge, a VIP road closure, a signal power failure and a CCTV failure. The rivals now include simplified versions of SCOOT [@hunt1981scoot] and SCATS [@sims1980scats]; they follow the published logic and are not the commercial systems.

**Three rounds.** {F:t1} is round 1. Version 7 is better on average, but v3 still wins the accident and the festival surge. Round 2 ({F:t2}) adds police officers. Round 3 ({F:t3}) adds the 120 s guarantee: v7-final is best in four events and close to the best in the other three.

FIG t1 stage_09 round_1 :: Round 1 on the corridor twin: delay in seven events for v3, v6 and v7 and the rivals.

FIG t2 stage_09 round_2 :: Round 2: police officers added, also for the fixed-time signal, to keep the comparison fair.

FIG t3 stage_09 round_3 :: Round 3: v7-final with the 120 s service guarantee.

{F:twait} shows why the guarantee was needed. Some movements waited more than 200 s, and one waited 898 s. With the guarantee the longest wait is 147 to 163 s, or 253 s when a signal is dark. This is still longer than the 100 s of a fixed cycle. {F:tclear} gives the clearing times and {F:tser} the queues over time.

FIG twait stage_09 corridor_twin_longest :: Longest wait of any movement before and after the 120 s guarantee.

FIG tclear stage_09 corridor_twin_minutes :: Minutes to clear after each event. Each controller is compared with its own normal day, so a controller with a very low normal queue is judged more strictly.

FIG tser stage_09 network_queue :: Vehicles stored in the corridor over 90 minutes in six events (seed 11). Shaded: the event.

{F:tmap} shows the roads during the accident, and {F:tfull} the extension to the full city with 348 signals and twelve controllers. There, v7 with and without police share the best results, and v7-final is slightly behind them in most events. {F:tbreak} shows where the remaining delay is.

FIG tmap stage_09 map_of_road :: Road loading during the accident (seed 11): SCATS-like control against Tetris v7-final.

FIG tfull stage_09 full_city :: The full city twin: delay in seven events for twelve controllers.

FIG tbreak stage_09 where_the :: Where the delay sits in the full city: at signals, at give-way junctions, waiting to enter a full road, and at the city boundary.

**What we learned.** The numbers looked too good: two to three times better than everything else. They needed an independent check before anybody could believe them.

# Stage 10. The SUMO reality check: v8 to v13

**What we wanted.** An independent judge. SUMO [@lopez2018sumo] simulates every vehicle, its lane changes and its driver, and we did not write it. {F:smap} shows the network.

FIG smap stage_10 sumo_network :: The SUMO network of Coimbatore (333 signals) with the test corridor highlighted.

**What happened first.** Our lead fell from two or three times to about 5 to 8 %. The reason was in our own twin: the rivals there served one arm at a time, while real signals serve opposite arms together. With equal phases the rivals became much stronger. This was the hardest result to accept and also the most useful one. The results of Stage 9 should therefore be read as a comparison of Tetris versions, not as the true lead over the rivals.

**The climb.** {F:climb} shows all versions after that check, and {F:every} splits them by event. The mistakes are left in.

FIG climb stage_10 the_climb :: The climb from v7 to v13 in SUMO on the tuning seeds. Red bars: versions that were worse than Max-Pressure (dashed line), v10 by only 2 s. The axis starts at 380 s.

FIG every stage_10 every_sumo :: Every SUMO version in every event on the tuning seeds.

| Version | What was tried | Result | Decision |
|---|---|---|---|
| v8 | Back-pressure in weight units | Won on seeds 1–3, lost on the test seeds | Rejected as default |
| v9 | Dynamic green from queue statistics; rerouting; stuck-green alert | Dynamic green hurt | Keep rerouting and alert only |
| v10 | Signals off in light traffic; self-adjusting green | 500 s, level with Max-Pressure | Kept |
| v11 | Everything together, real cameras | 504 s | Replaced |
| v12 | v11 without dynamic green | 476 s | Kept |
| v12b | Learns the discharge time; fewer alerts | 475 s | Kept |
| v13 | v4, v6 and v7 special mode, v8 in special mode only, police | 445 s | Kept |
| ICTM-Tetris | v13 with the blocked-lane tracing of v3 | 433 s | Final |

: The versions tested in SUMO, with mean time loss on the tuning seeds.

{F:v8} is a warning we keep on purpose. With three seeds, v8 looked like a winner. On new seeds it lost.

FIG v8 stage_10 v8_back :: The v8 trial: variant B won on three tuning seeds and later lost on the test seeds. The axis starts at 450 s.

{F:sabl} shows what each part is worth. The largest gains come from dropping the dynamic green and from the police officers. {F:est} shows that the estimator reduces the camera error from 12.5 to 7.4 W in heavy traffic and that police alerts fell from about 110 to 8 per run.

FIG sabl stage_10 what_each :: What each part of v13 is worth: time loss with one part removed or changed. The axis starts at 400 s.

FIG est stage_10 camera :: (a) Queue error of the raw camera and of the robust estimator. (b) Police alerts per run in oversaturated traffic.

**The verdict on unseen seeds.** At peak demand ({F:s07}) ICTM-Tetris (labelled v13-final) averages 423 s against 487 s for Max-Pressure and 502 s for Actuated. Without police officers it is 452 s, which is the fairer number against rivals that have none. In the festival surge Max-Pressure is better (647 against 664 s). In oversaturated traffic ({F:s10}) the lead is about 11 %. In the full city ({F:scity}) it is 32 % against Actuated. Max-Pressure gridlocks there, so we do not use it as the yardstick.

FIG s07 stage_10 sumo_corridor_peak :: SUMO corridor at peak demand on unseen seeds: time loss in seven events.

FIG s10 stage_10 sumo_corridor_oversaturated :: SUMO corridor in oversaturated demand on unseen seeds.

FIG scity stage_10 sumo_full :: SUMO full city with 333 signals on unseen seeds. Only about half of all trips finish within the 90 minutes for any controller.

**Foreign roads.** The public RESCO benchmark [@ault2021resco] has eight networks that we did not choose and did not tune for. {F:resco} shows ICTM-Tetris best on four, level with Max-Pressure on one, and behind on three.

FIG resco stage_10 resco :: The RESCO public benchmark: delay in seconds on eight foreign networks. Bold: best.

**What we learned.** Let somebody else's simulator judge you. The smaller number is the one we can defend.
