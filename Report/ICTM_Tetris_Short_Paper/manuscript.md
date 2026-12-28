# Abstract

A traffic queue behaves like the charge on a capacitor, and a green signal behaves like a closed switch. We use this idea to model SITRA Junction in Coimbatore as a circuit, and we test signal controllers on it with fourteen tests, from quiet traffic to a failed signal lamp. Our first controller, SITRA MPC, was slower than a common vehicle-actuated signal in thirteen of the fourteen tests. We therefore developed ICTM-Tetris, which treats vehicles as weighted blocks and picks the approach that fits best at that moment. All fourteen versions were run in all fourteen tests, including those that made things worse. The final controller has the lowest mean delay of eight controllers in every test. On arrival patterns not used for tuning it needs 26.2 s per vehicle, against 30.9 s for the best rival and 42.2 s for SITRA MPC. All results are simulations with assumed demand and lane capacities.

**Keywords:** traffic signal control, equivalent circuit, model predictive control, actuated control, Simscape, SUMO

# 1. Introduction

Most signals in Indian cities still run on fixed times, while the traffic in front of them changes every minute. Better methods exist. Webster's plan sets the best fixed times [@webster1958], actuated signals react to detectors [@fhwa2008timing], and max-pressure control serves the approach with the largest pressure [@varaiya2013maxpressure]. The open question for us was a practical one: which of them stays good when a lane is blocked, a camera freezes or a lamp fails?

The aim of this work is a controller for one real junction that keeps delay low on normal days and does not break down on bad ones. {F:flow} shows how we worked. We first turned the junction into a circuit, then fixed fourteen tests, and only then compared controllers. SITRA MPC came first. When it lost, ICTM-Tetris took its place and was improved version by version on the same tests.

FIG flow flow_approach 6.7 :: Method of approach. Each version of ICTM-Tetris goes back to the same fourteen tests.

# 2. System Considered

## 2.1 The junction

The first box of {F:flow} is the junction itself. SITRA Junction ({F:map}) lies on Avinashi Road, where the Kalapatti side road and the airport road join the main road. We model the surface signal, not the flyover above it.

The three approaches in {F:map} share one signal and one exit, so only one of them can be green at a time, and every change costs 3 s of yellow. The capacities are 0.65, 0.35 and 0.25 vehicles per second for B1, B2 and B3, and 0.45 for the exit B4. These values are assumed, not counted on site. The exit is therefore the bottleneck: a long green on B1 can fill it faster than it empties.

FIG map map_sitra 5.0 :: SITRA Junction, redrawn from OpenStreetMap [@haklay2008osm]. Three approaches (B1 Hope College, B2 Kalapatti, B3 Airport Road) share one exit, B4 towards Goldwins.

## 2.2 Mathematical model

To treat this junction as electrical engineers, we translate each traffic quantity into a circuit quantity, as in {T:lang}. Circuit models of road traffic exist [@tolmachev2019circuits]; here the same circuit is also used to judge the controllers.

| Traffic | Circuit | Scale |
|---|---|---|
| Queue on an approach | Voltage of a capacitor | 1 vehicle = 1 V on 1 F |
| Arriving vehicles | Current source | 1 vehicle/s = 1 A |
| Green signal | Closed switch (MOSFET) | gate = 1 |
| Yellow | Dead time | all gates = 0 for 3 s |

TAB lang :: The same junction in the two languages.

With this table, the queue of approach $i$ follows Kirchhoff's current law, {E:kcl}. The exit collects whatever the three approaches release, {E:exit}:

EQ kcl :: C\,\frac{dv_i}{dt}=a_i-g_i\,d_i,\qquad d_i=\mathrm{min}\left(s_i,\frac{v_i}{\Delta t}\right),\qquad i=1,2,3

EQ exit :: C\,\frac{dv_4}{dt}=\sum_{i=1}^{3} g_i\,d_i-d_4

Here $v_i$ is the queue, $a_i$ the arrival rate, $s_i$ the capacity and $g_i$ the gate, which is 1 for green. Two greens at once would be a short circuit, so {E:excl} must always hold:

EQ excl :: g_1+g_2+g_3\le 1

A controller only chooses $g_i$. We judge it by the mean delay in {E:delay}, the total waiting time divided by the number of vehicles $N$ that arrived. It counts the three approaches, not the exit road.

EQ delay :: D=\frac{1}{N}\int_0^{T}\left(v_1+v_2+v_3\right)dt

# 3. Proposed Approach

## 3.1 First approach: SITRA MPC

Our first controller, SITRA MPC, works in a cycle of 63 s. After three yellows, 54 s of green remain, and they are shared within the limits of {E:mpcc}:

EQ mpcc :: G_1+G_2+G_3=54\ \mathrm{s},\qquad 12\le G_i\le 30\ \mathrm{s}

Each approach first receives 12 s. The other 18 s are given out one by one to the approach with the highest score in {E:mpcs}, which grows with the queue and with the expected arrivals $\hat a_i$; the constant $b_i$ protects the two side roads. It is a fast greedy rule inside the limits of a predictive design, not a full optimiser.

EQ mpcs :: \sigma_i=v_i+10\,\hat a_i+b_i,\qquad \sigma_i\leftarrow 0.985\,\sigma_i\text{  after each second received}

## 3.2 From SITRA MPC to ICTM-Tetris

In our tests SITRA MPC was slower than a common actuated signal in thirteen of fourteen cases (Section 4.3). Two faults explain this. It divides a fixed cycle, so even an empty road gets its 12 s, and it believes every camera reading. More tuning would not remove either of them. We kept what had worked, that is the junction, the circuit, the interlock and the tests, and replaced only the way of deciding. SITRA MPC asks "how do I divide this cycle?". ICTM-Tetris asks "which approach fits best right now?". There is no cycle any more. Vehicles are weighted blocks, a green is the placement of a piece, and the exit road is the space that must not fill up. ICTM stands for Intra-City Traffic Management.

## 3.3 The fourteen versions

ICTM-Tetris grew in fourteen versions. {T:ver} gives the main change of each one, and Section 4.4 shows what each change was worth.

| Version | Main change |
|---|---|
| v1 | Vehicles become weighted blocks, a green becomes a piece |
| v2 | Eleven repairs, among them blocks that release step by step |
| v3 | Decides by how fast an approach empties |
| v4 | Prediction with a Kalman filter and a look at the next roads |
| v5 | Rebuilds the queue of a junction without camera |
| v6 | Real camera range of 60 m |
| v7 | City rules: nobody waits over 120 s, police officers on call |
| v8 | Back-pressure from the exit road |
| v9 | Green time from queue statistics, rerouting |
| v10 | Minimum green adjusts itself, blocks by road area |
| v11 | All parts together |
| v12 | Statistical green removed, discharge rate learned |
| v13 | Rules of v3 combined with the best city parts |
| v14 | Learns arrivals and camera noise, extends a green that will clear |
| Final | Longest green 50 s, lower limit for an empty road |

TAB ver :: The versions of ICTM-Tetris.

## 3.4 The final version

{F:algo} shows the final algorithm, which runs once per second. The left side finds out what is true, and the right side decides.

FIG algo flow_algorithm 6.05 :: Flowchart of ICTM-Tetris (final version). Orange: learning and choosing. Yellow: decisions. The police mode, which was made for city networks, is not drawn.

The box "Score every approach" in {F:algo} is {E:score}. $V_i$ is the weight of the queue (0.4 per car), $\hat s_i$ the measured discharge rate, $w_i$ the time since the last green, $p$ the alarm level of the exit and $f$ its fill. $\mu(f)$ holds traffic back when the exit is more than 30% full.

EQ score :: S_i=\hat s_i\,V_i\,(1+0.02\,w_i)\,(1-p)\,(1-f^2)\,\mu(f)

The box "Correct it with the camera" uses the gain in {E:gain}, where $\hat R$ is the camera noise learned from past errors [@mehra1970] and $Q$ the uncertainty of the count. A clean camera is trusted, a noisy one much less. The "extension" is allowed when {E:clr} says the queue will clear within 25 s more, with $\hat a_i$ now the learned arrival rate:

EQ gain :: K=\frac{\sqrt{Q^2+4Q\hat R}-Q}{2\hat R},\qquad 0.15\le K\le 0.6

EQ clr :: T_c=\frac{v_i}{\hat s_i-\hat a_i}

{T:set} lists the final settings and the version that brought each of them.

| Setting | Final value | Came from |
|---|---|---|
| Minimum green | 10 s, shrinks to 7 s if wasted | v3, v10 |
| Maximum green | 50 s, up to 75 s if the queue will clear | final, v14 |
| Yellow | 3 s | SITRA MPC |
| Longest wait before being next | 120 s | v7 |
| Exit alarm | on at 80%, off at 60% | v2 |
| Frozen camera | same value for 8 s | v3 |
| Trust in the camera | 0.15 to 0.6, learned | v14 |
| Weight of a car | 0.4 | v1 |

TAB set :: Main settings of the final controller.

# 4. Results and Discussions

## 4.1 Circuit simulation

{E:kcl} to {E:excl} were built as a physical circuit in Simscape with two layers. The first layer is the traffic itself ({F:traffic}). Each arrival source charges its capacitor, and each departure source moves charge to the B4 node when its gate is on. The lower part computes the departures from {E:kcl}, and the interlock enforces {E:excl}.

FIG traffic schematic_traffic 6.3 :: Traffic equivalent circuit, redrawn from the Simscape model `SITRA_S5_Physical.slx`. Orange tags with the same name are connected. The clamp on the exit queue, not active by default, is left out.

The gates in {F:traffic} are only numbers. In a signal cabinet they must switch real lamps, and that is the second layer ({F:power}). It takes 230 V mains down to a 24 V bus with a rectifier and a buck converter [@erickson2020], and three MOSFETs feed the signal heads. The gates pass three protections before they reach a MOSFET.

The two layers do what the equations say. All eight controllers of this paper were played through the circuit of {F:traffic} in eight of the tests, 64 runs in total, and the capacitor voltages followed the calculated queues within 8.7 µV. The controllers decide in MATLAB, and the circuit replays their gates. For these runs, the calculated queues and the circuit therefore give the same result.

FIG power schematic_power 6.7 :: Power path from the mains to the signal heads, redrawn from the same model. The bleed resistor, the minimum load and the two voltmeters are left out. Component values are design placeholders.

## 4.2 The fourteen tests

With the model trusted, we need fair conditions. The tests move from normal days to broken equipment. Every graph in this section shows only what is done to the junction, not how a controller reacts. Except in T6, arrivals are random; five patterns were used to tune the controllers and ten unseen patterns to check them. Delays are quoted for the unseen patterns unless stated otherwise.

{T:cases} lists all cases. Field counts are not available, so the arrivals are generated; B1, B2 and B3 share the demand roughly as 10:7:5.

| Group | Case | What happens |
|---|---|---|
| Steady demand | T1 to T4 | 0.15, 0.25, 0.35 and 0.50 vehicles/s |
| Congestion | T5 | Demand steps 0.15, 0.35, 0.25 vehicles/s |
| | T6, T7 | B1 surge from 0.10 to 0.30 vehicles/s, 200 to 400 s |
| | T8 | Start with 50 vehicles in the queue |
| Disturbance or fault | T9 | B1 capacity halved, 200 to 400 s |
| | T10 | Exit capacity reduced by 80%, 200 to 350 s |
| | T11 | Eight vehicles on B2 every 60 s, 200 to 500 s |
| | T12 | B1 camera frozen, 200 to 500 s |
| | T13 | Noise on all cameras, whole run |
| | T14 | B3 lamp off, 300 to 360 s |

TAB cases :: The fourteen cases.

**Steady demand (T1 to T4).** The first question is simply how much traffic the junction can take. T1 and T2 stay far below the exit capacity ({F:t1}, {F:t2}).

PAIR t1 test_T01 t2 test_T02 :: T1, low demand: 0.15 vehicles/s, one third of the exit capacity. || T2, moderate demand: 0.25 vehicles/s, an ordinary day.

T3 comes close to the limit and T4 crosses it ({F:t3}, {F:t4}). In T4 more vehicles arrive than can leave, so no controller can win; it can only lose slowly.

PAIR t3 test_T03 t4 test_T04 :: T3, high demand: 0.35 vehicles/s, 78% of the exit capacity. || T4, oversaturated: 0.50 vehicles/s, 111% of the exit capacity.

**Congestion (T5 to T8).** Real demand does not stay constant. T5 steps between the levels above ({F:t5}), and T6 triples the traffic on B1 alone for 200 s ({F:t6}).

PAIR t5 test_T05 t6 test_T06 :: T5, step demand: 0.15, 0.35 and 0.25 vehicles/s, 300 s each. || T6, surge on B1 with fixed arrivals, from 0.10 to 0.30 vehicles/s.

T7 repeats this surge with random arrivals, to see whether a good T6 was luck ({F:t7}). T8 begins after the damage is done, with 50 vehicles already waiting ({F:t8}).

PAIR t7 test_T07 t8 test_T08 :: T7, the same surge with random arrivals (one run, 45 s mean). || T8, congested start: queues at time zero.

**Disturbances on the road (T9 to T11).** From here on the demand is moderate, as in T2, and something else goes wrong. Half of B1 is blocked in T9 ({F:t9}), and the common exit almost closes in T10 ({F:t10}).

PAIR t9 test_T09 t10 test_T10 :: T9, incident on B1: half of its capacity is lost for 200 s. || T10, exit blocked: B4 keeps 20% of its capacity for 150 s.

In T11 the vehicles on B2 come in groups, as from an upstream signal ({F:t11}). The last three tests leave the road alone and attack the equipment, beginning with a camera that keeps showing an old number ({F:t12}).

PAIR t11 test_T11 t12 test_T12 :: T11, platoons on B2: eight vehicles every 60 s. || T12, frozen camera on B1: it shows 2 vehicles for 300 s, whatever the true queue is.

**Faulty equipment (T12 to T14).** After the frozen camera of {F:t12}, T13 makes every reading wrong by about two vehicles ({F:t13}), and T14 switches off the B3 lamp although the controller asks for green ({F:t14}).

PAIR t13 test_T13 t14 test_T14 :: T13, camera noise with a standard deviation of 2 vehicles. || T14, B3 lamp off for 60 s: the queue waits until the green returns.

## 4.3 SITRA MPC in the fourteen tests

The first controller to face these cases is SITRA MPC. {F:scar} puts its fourteen tests into one picture. SITRA MPC survives most of them: the dark patches after an event fade again. T3 and T4 do not fade. T4 cannot, but T3 is below the exit capacity, so there the controller wastes green.

FIG scar sitra_carpet 6.7 :: SITRA MPC in all fourteen tests: total queue on B1 to B3 over time (mean of the tuning runs). Darker is longer. T6 and T7 last 600 s.

Whether that is good depends on the rival. {F:sact} compares it with an actuated signal, which simply leaves a green when the road is empty. SITRA MPC is slower in thirteen tests, by 29 to 59%. It wins only T13, where noise makes the actuated signal wait for vehicles that are not there.

FIG sact sitra_vs_actuated 6.7 :: Mean delay of SITRA MPC and of the actuated signal in each test. The label is the extra delay of SITRA MPC; red marks the one test it wins.

## 4.4 Fourteen versions in fourteen tests

With this reference known, every version of {T:ver} takes the same fourteen tests. SITRA MPC stays in each graph for comparison. Versions 1 to 12 were made for road networks, so we rebuilt their decision rules for this junction; versions 3, 13, 14 and the final one agree with the earlier MATLAB results. Parts that need neighbouring junctions have nothing to act on here.

Version 1 already beats SITRA MPC in twelve tests, but it collapses in T8 ({F:v1}): it releases a queue only if all of it fits on the exit road, and 25 vehicles do not fit into 20 places. Version 2 repairs this and ten other faults ({F:v2}), yet it changes too often and becomes slower at high demand.

PAIR v1 version_v1 v2 version_v2 :: Version 1: vehicles as blocks. The red bar marks a test where it is clearly slower than SITRA MPC. || Version 2: eleven repairs. T8 falls from 142 to 61 s, T3 rises from 34 to 46 s.

Version 3 answers this by scoring how fast an approach empties and by staying until it is empty. This is the largest step of all ({F:v3}). Versions 4 to 6 add prediction, the rebuilding of a blind junction and real camera ranges. On one junction these three are the same controller, and they gain nothing over version 3 ({F:v4}).

PAIR v3 version_v3 v4 version_v4 :: Version 3: decides by discharge. It beats SITRA MPC in all fourteen tests. || Versions 4, 5 and 6: identical on a single junction.

Version 7 was tuned for the city, with a promise that nobody waits over 120 s and planned greens. The junction pays for it with 4 s more delay ({F:v7}). Version 8 adds back-pressure from the exit road, which changes almost nothing here ({F:v8}).

PAIR v7 version_v7 v8 version_v8 :: Version 7: city rules and a waiting-time promise. || Version 8: back-pressure. Its mean differs from version 7 by less than 0.1 s.

Version 9 sets the green from the mean and spread of the queues and is the slowest since version 2 ({F:v9}). Version 10 lets the minimum green shrink when it is wasted, which helps most in light traffic ({F:v10}).

PAIR v9 version_v9 v10 version_v10 :: Version 9: green from queue statistics. || Version 10: self-adjusting minimum green. T1 falls to 10.0 s.

Version 11 puts everything together with a Kalman filter, and more parts do not make it better ({F:v11}). Version 12 removes the statistical green of version 9 and learns the discharge rate instead ({F:v12}).

PAIR v11 version_v11 v12 version_v12 :: Version 11: all parts together. || Version 12: without the statistical green.

Version 13 brings the junction rules of version 3 back and keeps the useful parts of versions 7 to 12 ({F:v13}). Version 14 learns the arrivals and the camera noise. The gain is small except where it was aimed, in T13, which falls from 19.2 to 17.3 s ({F:v14}).

PAIR v13 version_v13 v14 version_v14 :: Version 13: the best parts of versions 3 to 12. || Version 14: learns arrivals and camera noise.

The final version changes two settings of version 14: the maximum green becomes 50 s, and a road counts as empty later ({F:vf}). {F:vbar} sets all the means side by side. Progress was not a straight line. Versions 7 to 11 fell behind even the actuated signal, and they are shown because they explain what the final controller leaves out.

FIG vf version_final 3.6 :: Final version. It is faster than SITRA MPC in every test, by 19 to 47%.

FIG vbar bar_versions 6.7 :: Mean delay over the fourteen tests, from SITRA MPC to the final version. Bars and numbers: unseen arrivals. Circles: tuning arrivals.

The mean hides where the time was won. {F:vheat} opens it test by test. The final version is best in twelve tests. Version 3 is still the best in T4 by 0.4 s, and versions 13 and 14 are better in T6 by 0.4 s.

FIG vheat heat_versions 6.7 :: All versions in all tests: mean delay in seconds. Colour: delay divided by the best version in that test. Bold: best version.

{F:vmat} asks the same question the other way round: how often does one version beat another? The dark lower rows are versions 13, 14 and final. Version 3 also has a dark row, which is why its rules became the core of the final controller.

FIG vmat version_matrix 6.2 :: Every version against every other: number of tests, out of 14, that the version in the row wins against the version in the column. Pairs that do not add up to 14 have ties.

## 4.5 ICTM-Tetris against seven controllers

The final version now meets seven other controllers: SITRA MPC, Webster [@webster1958], Actuated [@fhwa2008timing], Max-Pressure [@varaiya2013maxpressure], SOTL [@gershenson2005sotl], Cycle MP [@anderson2018cycle] and capacity-aware back-pressure [@gregoire2015capacity]. For each test, the left graph shows the queue over time (mean of the tuning runs) and the right graph the delay that results from it. Beige marks the event.

RES 1 :: T1. Low demand :: With little traffic, time is lost mainly by serving empty roads. In {F:q1} all queues are short, but the cycle-based controllers keep a higher floor. ICTM-Tetris leaves an empty road at once and needs 9.1 s against 11.1 s for SOTL ({F:d1}).

RES 2 :: T2. Moderate demand :: On an ordinary day the order stays the same. {F:q2} shows ICTM-Tetris below the others for most of the run, and {F:d2} gives a lead of 1.9 s over SOTL and 2.7 s over Actuated.

RES 3 :: T3. High demand :: Close to capacity the field splits. In {F:q3} SITRA MPC and four others build up long queues, while Actuated, SOTL and ICTM-Tetris stay lower. The lead over SOTL shrinks to 1.3 s ({F:d3}).

RES 4 :: T4. Oversaturated demand :: Here every line in {F:q4} climbs to the end, as Section 4.2 predicted. ICTM-Tetris climbs most slowly, but 103 s per vehicle is still a jam ({F:d4}). Only less traffic or more road would solve this test.

RES 5 :: T5. Step demand :: The step up at 300 s separates the controllers in {F:q5}, and the step down at 600 s shows who recovers. ICTM-Tetris keeps the lowest peak, with 18.8 s against 20.3 s for SOTL ({F:d5}).

RES 6 :: T6. Surge on B1, fixed arrivals :: A surge on one road needs more green there without forgetting the others. ICTM-Tetris holds the queue lowest in {F:q6} and wins with 14.8 s ({F:d6}). Cycle MP is slower overall but returns to normal earlier.

RES 7 :: T7. Surge on B1, random arrivals :: The result of T6 was not luck. With random arrivals the shapes in {F:q7} repeat, and the lead over SOTL grows from 1.5 to 2.1 s ({F:d7}).

RES 8 :: T8. Congested start :: All controllers start from the same 50 vehicles, so {F:q8} is a race downhill. Actuated, SOTL and ICTM-Tetris run almost together. ICTM-Tetris has the lowest delay by 1.2 s ({F:d8}), although SOTL is the first to be back to normal.

RES 9 :: T9. Incident on B1 :: Half of B1 is gone, yet the orange line in {F:q9} barely reacts, because the controller measures the slower discharge and adapts its choice. The delay is 16.7 s, 2.2 s above T2, while SITRA MPC rises to 30.8 s ({F:d9}).

RES 10 :: T10. Exit blocked :: When the exit closes, no green can help, and all queues in {F:q10} rise together. What counts is not filling the junction. ICTM-Tetris still has the lowest delay ({F:d10}), but SOTL recovers faster. In one of the ten unseen runs the police mode took over, which the rivals do not have.

RES 11 :: T11. Platoons on B2 :: The groups of eight appear as steps in {F:q11}. ICTM-Tetris clears each group before the next one arrives. The lead over SOTL is only 1.0 s, whereas controllers with a cycle need 49 s or more ({F:d11}).

RES 12 :: T12. Frozen camera on B1 :: This test turns the ranking around. SOTL, second in most tests, believes the frozen number and its queue grows in {F:q12} until it is last with 59.7 s ({F:d12}). ICTM-Tetris notices that the number does not move, counts vehicles instead, and needs only 15.7 s.

RES 13 :: T13. Camera noise :: This was the only win of SITRA MPC over Actuated. {F:q13} shows why: noise makes Actuated hold its greens too long. Learning the noise ({E:gain}) lets ICTM-Tetris win here as well, with 17.0 s against 20.8 s for SOTL and 21.1 s for SITRA MPC ({F:d13}).

RES 14 :: T14. Lamp off on B3 :: The B3 green has no effect for 60 s. ICTM-Tetris sees that nothing moves, serves the others and returns to B3 later, so the bump in {F:q14} is small. It also has the fastest recovery of all eight controllers ({F:d14}).

## 4.6 The complete picture

Test by test the lead was sometimes large and sometimes one second. {F:rank} shows that it never disappears: ICTM-Tetris holds rank 1 from T1 to T14, while every other controller changes places. SOTL falls in T12 and Actuated in T13, both because of a camera.

FIG rank rank_bump 6.7 :: Rank of the eight controllers by mean delay in each test (unseen arrivals).

{F:cheat} adds the size of the gaps. Only Actuated and SOTL stay pale in most rows; they are the serious rivals. The column of ICTM-Tetris is pale from top to bottom.

FIG cheat heat_controllers 6.7 :: All controllers in all tests: mean delay in seconds. Colour: delay divided by the best controller in that test. Bold: best.

A result can also come from tuning too closely to the test data. {F:over} checks this. Arrivals never used for tuning give the same first place, 26.2 s against 26.8 s, and no controller changes its delay by more than 3 s. The first place also holds in all tests when the queue on the exit road is counted (tuning arrivals). {F:polar} shows where the gain over SITRA MPC comes from: it is about half at high demand and smallest with camera noise.

PAIR over overall_dumbbell polar polar_fingerprint :: Mean delay over all tests, on unseen and on tuning arrivals. || Delay relative to SITRA MPC (100%) in each test. Closer to the centre is better.

The reason is visible in the signals themselves. {F:green} compares the greens of both controllers in the surge of T6. SITRA MPC mixes long greens with fragments of a few seconds. ICTM-Tetris uses short, regular greens in quiet times and longer ones when the surge comes.

FIG green green_barcode 6.7 :: Who has green in T6. White gaps are yellow time.

One junction is not a city. The city form of the controller (version 13) was therefore tested in SUMO [@lopez2018sumo] on the Avinashi Road corridor and the full Coimbatore network, and on the public RESCO networks [@ault2021resco]. {F:net} shows 7 to 32% less time loss in Coimbatore. On RESCO it wins on four networks, ties on one and loses on three; on ingolstadt7 the loss is large, 63%.

FIG net networks 6.7 :: ICTM-Tetris (version 13) against the best rival on each road network. In the corridor and city rows the controller can call police officers, except where noted. In the full city, rivals that ended in gridlock are not counted.

## 4.7 Limitations

1. All results come from simulation. Demand and capacities are assumed, so counts at SITRA Junction are the first thing to do next.
2. The bench has one lane group per approach, no pedestrians and no start-up loss.
3. The settings were tuned on the same fourteen tests. The unseen runs use new arrivals, not new kinds of tests.
4. ICTM-Tetris has the lowest delay but not always the fastest recovery, and in T6 it switched more often than all others.
5. Versions 1 to 12 were rebuilt for one junction, so their results here do not describe how they behave on a network.
6. Versions 14 and final have not yet been tested in SUMO.

# 5. Conclusions

We modelled SITRA Junction as a circuit, fixed fourteen tests and let the controllers compete. Our first one, SITRA MPC, lost to a simple actuated signal, because it was tied to a cycle and trusted its cameras. ICTM-Tetris removed both weaknesses. It took fourteen versions, and several of them were steps back. The final controller is the best of the eight in all fourteen tests, with 38% less delay than SITRA MPC and 15% less than the best rival, and it keeps this place when a camera freezes, a lamp fails or an exit is blocked. The limits above are real, but they concern what has not been measured yet. The next step is to count the traffic at SITRA Junction, repeat the fourteen tests with those numbers and prepare a trial on the road.

# References

::: {#refs}
:::
