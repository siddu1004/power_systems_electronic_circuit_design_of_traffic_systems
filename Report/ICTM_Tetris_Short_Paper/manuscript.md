# Abstract

A traffic queue behaves like the charge on a capacitor, and a green signal behaves like a closed switch. We use this idea to model SITRA Junction in Coimbatore as a circuit in Simscape. The capacitor voltages follow the traffic model within 8.7 µV, and they follow single vehicles in the traffic simulator SUMO with a median correlation of 0.92. On this model we test signal controllers in fourteen cases, from quiet traffic to a failed signal lamp. Our first controller, SITRA MPC, was slower than a common vehicle-actuated signal in thirteen cases. We therefore developed ICTM-Tetris, which treats vehicles as weighted blocks and picks the approach that fits best at that moment. After fourteen versions it has the lowest mean delay of eight controllers in all fourteen cases: 26.2 s per vehicle, against 30.9 s for the best rival. In SUMO it stays first at the junction, with a smaller lead (28.4 against 33.1 s), and it also leads on the Avinashi Road corridor and in the city network with 333 signals. On eight public RESCO networks it wins four, ties one and loses three. All results are simulations with assumed demand and lane capacities.

**Keywords:** traffic signal control, equivalent circuit, model predictive control, actuated control, Simscape, SUMO, RESCO

# 1. Introduction

Most signals in Indian cities still run on fixed times, while the traffic in front of them changes every minute. Better methods exist. Webster's plan sets the best fixed times [@webster1958], actuated signals react to detectors [@fhwa2008timing], and max-pressure control serves the approach with the largest pressure [@varaiya2013maxpressure]. The open question for us was a practical one: which of them stays good when a lane is blocked, a camera freezes or a lamp fails?

The aim of this work is a controller for one real junction that keeps delay low on normal days and does not break down on bad ones. {F:flow} shows how we worked. We first turned the junction into a circuit and checked that the circuit behaves like traffic. Then we fixed fourteen tests, and only then compared controllers. SITRA MPC came first. When it lost, ICTM-Tetris took its place, was improved version by version, and was finally taken to larger road networks.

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

## 2.3 The model in Simscape

{E:kcl} to {E:excl} were then built with physical components in Simscape. {F:top} is the top level of this model, `SITRA_S5_Physical.slx`. Arrivals, gates and capacities enter from the left. Layer A is the traffic, Layer B is the electronics that switch the real lamps.

FIG top model_top 6.5 :: Top level of the Simscape model, redrawn for reading. The two pictures inside are the original diagrams of {F:rt} and {F:rp}.

{F:rt} shows Layer A as it is in MATLAB. Three capacitors, C_B1 to C_B3, store the queues, and C_B4 stores the vehicles on the exit road. {F:rp} shows Layer B, the path from the 230 V mains to the signal heads. Both diagrams are large, so {F:traffic} and {F:power} repeat them in a simple form.

LAND rt real_traffic 9.1 :: Original Simscape diagram of Layer A, the traffic equivalent circuit, exported from MATLAB.

LAND rp real_power 10.1 :: Original Simscape diagram of Layer B, the power path with its control and protection, exported from MATLAB.

In {F:traffic}, each arrival source charges its capacitor. When a gate is on, a departure source moves the charge to the B4 node. The lower part computes the departures of {E:kcl}, and the interlock enforces {E:excl}.

FIG traffic schematic_traffic 6.0 :: Simple equivalent of {F:rt}. Orange tags with the same name are connected. The clamp on the exit queue, not active by default, and the logging blocks are left out.

The gates of {F:traffic} are only numbers. {F:power} turns them into light. A rectifier and a buck converter [@erickson2020] make a 24 V bus, and three MOSFETs feed the signal heads. Each gate passes three protections first.

FIG power schematic_power 6.5 :: Simple equivalent of {F:rp}. The bleed resistor, the minimum load and the meters are left out. Component values are design placeholders.

Layer B does its work: after the start-up the bus of {F:bus} settles near 24 V, and only one lamp of {F:lamp} is on at a time.

PAIR bus power_bus lamp power_lamps :: Layer B in Simscape: voltage of the 24 V bus. || Layer B in Simscape: current in the three signal heads.

## 2.4 Does the circuit behave like traffic?

A circuit is only useful here if its voltages really are the queues. We checked this in three steps.

**Step 1: the circuit against the equations.** SITRA MPC, the controller of Section 3.2, drove the circuit through a traffic surge. In {F:pv} the lines are the voltages of the four capacitors and the circles are the queues of the traffic model. They lie on each other.

FIG pv proof_voltage 6.7 :: Capacitor voltages in Simscape (lines) and queues of the traffic model (circles, every 12 s) in the surge test T6. One volt is one vehicle.

The difference in {F:pe} never exceeds 1.3 µV, about a millionth of a vehicle. This was not a lucky run. {F:pr} repeats the check with all eight controllers of this paper in eight tests, and the largest error is 8.7 µV.

PAIR pe proof_error pr proof_runs :: Largest error of the four capacitors in the run of {F:pv}. || Largest error in µV of 64 Simscape runs: eight controllers in eight tests.

**Step 2: the circuit against the logic of a queue.** {F:ps} zooms into one red and one green of {F:pv}. In red, the voltage rises by 0.30 V per second, exactly the 0.30 vehicles per second that arrive. In green it falls by 0.35 V per second, because 0.65 leave and 0.30 still arrive. A rising line means traffic coming in, a falling line means traffic going out. No vehicle is lost either: in {F:pc} the charge that came in equals the charge that left plus the charge still stored.

PAIR ps proof_slope pc proof_charge :: One red and one green on B1. The slope is the net flow of vehicles. || Charge balance of the whole circuit. 172 vehicles come in, 167.6 leave, 4.4 are still waiting.

**Step 3: the circuit against single vehicles.** Field counts are not available, so we used SUMO [@lopez2018sumo] as an independent judge. It moves every vehicle with its own driver. Both models received the same arrivals and the same greens. Only the discharge rate of the drivers was set to our capacities. {F:pt} shows that the queue rises and falls together in both.

PAIR pt proof_sumo_time pm proof_sumo_scatter :: Queue in the circuit and in SUMO, with the same arrivals and greens (SITRA MPC, T6). || Mean queue of 44 runs in tests T1 to T8. On the dashed line both models agree.

Over 44 runs the median correlation is 0.92 (lowest 0.59), and most points of {F:pm} lie near the line. For ICTM-Tetris the mean queue is 11.6 vehicles in the circuit and 11.7 in SUMO. For SITRA MPC the circuit is too strict, 18.0 against 13.1. This controller gives many greens of only a few seconds; a real vehicle still slips through, while the circuit passes only a part of one. We keep this in mind and test all controllers in SUMO as well (Section 4.3). With this limit, the circuit can be treated as a traffic model of the junction. It is not a proof against real counts, which are still missing.

# 3. Proposed Approach

## 3.1 The fourteen test cases

The model can now be trusted as a test bench, so the next step is fair test conditions. The tests move from normal days to broken equipment. Every graph in this section shows only what is done to the junction, not how a controller reacts. The bars are the vehicles of one run, counted every 30 s. Except in T6, arrivals are random; five patterns were used to tune the controllers and ten unseen patterns to check them. Delays are quoted for the unseen patterns unless stated otherwise.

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

PAIR t1 test_T01 t2 test_T02 :: T1, low demand: 0.15 vehicles/s on average, one third of the exit limit. || T2, moderate demand: 0.25 vehicles/s, an ordinary day.

T3 comes close to the limit and T4 crosses it ({F:t3}, {F:t4}). In T4 more vehicles arrive than can leave, so no controller can win; it can only lose slowly.

PAIR t3 test_T03 t4 test_T04 :: T3, high demand: 0.35 vehicles/s, 78% of the exit capacity. || T4, oversaturated: 0.50 vehicles/s, 111% of the exit capacity.

**Congestion (T5 to T8).** Real demand does not stay constant. T5 steps between the levels above ({F:t5}), and T6 triples the traffic on B1 alone for 200 s ({F:t6}).

PAIR t5 test_T05 t6 test_T06 :: T5, step demand: 0.15, 0.35 and 0.25 vehicles/s, 300 s each. || T6, surge on B1 with fixed arrivals, from 0.10 to 0.30 vehicles/s.

T7 repeats this surge with random arrivals, to see whether a good T6 was luck ({F:t7}). T8 begins after the damage is done, with 50 vehicles already waiting ({F:t8}).

PAIR t7 test_T07 t8 test_T08 :: T7, the same surge with random arrivals (one run). || T8, congested start: queues at time zero.

**Disturbances on the road (T9 to T11).** From here on the demand is moderate, as in T2, and something else goes wrong. Half of B1 is blocked in T9 ({F:t9}), and the common exit almost closes in T10 ({F:t10}).

PAIR t9 test_T09 t10 test_T10 :: T9, incident on B1: half of its capacity is lost for 200 s. || T10, exit blocked: B4 keeps 20% of its capacity for 150 s.

In T11 the vehicles on B2 come in groups, as from an upstream signal ({F:t11}). The last three tests leave the road alone and attack the equipment, beginning with a camera that keeps showing an old number ({F:t12}).

PAIR t11 test_T11 t12 test_T12 :: T11, platoons on B2: eight vehicles every 60 s. || T12, frozen camera on B1: it shows 2 vehicles for 300 s, whatever the true queue is.

**Faulty equipment (T12 to T14).** After the frozen camera of {F:t12}, T13 makes every reading wrong by about two vehicles ({F:t13}), and T14 switches off the B3 lamp although the controller asks for green ({F:t14}).

PAIR t13 test_T13 t14 test_T14 :: T13, camera noise with a standard deviation of 2 vehicles. || T14, B3 lamp off for 60 s: the queue waits until the green returns.

## 3.2 First algorithm: SITRA MPC

Our first controller, SITRA MPC, works in a cycle of 63 s. After three yellows, 54 s of green remain, and they are shared within the limits of {E:mpcc}:

EQ mpcc :: G_1+G_2+G_3=54\ \mathrm{s},\qquad 12\le G_i\le 30\ \mathrm{s}

Each approach first receives 12 s. The other 18 s are given out one by one to the approach with the highest score in {E:mpcs}, which grows with the queue and with the expected arrivals $\hat a_i$; the constant $b_i$ protects the two side roads. It is a fast greedy rule inside the limits of a predictive design, not a full optimiser.

EQ mpcs :: \sigma_i=v_i+10\,\hat a_i+b_i,\qquad \sigma_i\leftarrow 0.985\,\sigma_i\text{  after each second received}

{F:scar} puts its fourteen tests into one heat map. SITRA MPC survives most of them: the dark patches after an event fade again. T3 and T4 do not fade. T4 cannot, but T3 is below the exit capacity, so there the controller wastes green.

FIG scar sitra_carpet 6.7 :: SITRA MPC in all fourteen tests: total queue on B1 to B3 over time (mean of the tuning runs). Darker is longer. T6 and T7 last 600 s.

## 3.3 SITRA MPC against other algorithms

Whether that is good depends on the rivals. {F:riv} compares SITRA MPC with six known methods: Webster [@webster1958], Actuated [@fhwa2008timing], Max-Pressure [@varaiya2013maxpressure], SOTL [@gershenson2005sotl], Cycle MP [@anderson2018cycle] and capacity-aware back-pressure [@gregoire2015capacity]. Green cells beat SITRA MPC, red cells are worse.

FIG riv heat_rivals 6.7 :: SITRA MPC and six other algorithms: mean delay in seconds. Colour: delay divided by that of SITRA MPC. Bold: best of the seven.

Two columns of {F:riv} are almost completely green, Actuated and SOTL. Actuated is the more telling one, because it is the simple signal that many cities already use. {F:sact} shows the gap: SITRA MPC is slower in thirteen tests, by 29 to 59%. It wins only T13, where noise makes the actuated signal wait for vehicles that are not there. This is the result of the circuit; Section 4.3 shows that single vehicles in SUMO are kinder to SITRA MPC.

FIG sact sitra_vs_actuated 6.7 :: Mean delay of SITRA MPC and of the actuated signal. The label is the extra delay of SITRA MPC; red marks the one test it wins.

## 3.4 The new algorithm: ICTM-Tetris

A simple actuated signal beats our controller, so {F:sact} told us what to change. SITRA MPC divides a fixed cycle, so even an empty road gets its 12 s, and it believes every camera reading. We kept what had worked, that is the junction, the circuit, the interlock and the tests, and replaced only the way of deciding. SITRA MPC asks "how do I divide this cycle?". ICTM-Tetris asks "which approach fits best right now?". There is no cycle any more. Vehicles are weighted blocks, a green is the placement of a piece, and the exit road is the space that must not fill up. ICTM stands for Intra-City Traffic Management.

{F:algo} shows the full algorithm, which runs once per second. The left side finds out what is true, and the right side decides.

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

## 3.5 The fourteen versions of ICTM-Tetris

The algorithm of {F:algo} was not designed in one step. ICTM-Tetris grew in fourteen versions. {T:ver} gives the main change of each one. The graphs after it show what each change was worth.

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

Each version of {T:ver} takes the same fourteen tests as SITRA MPC. In the graphs, the blue line is SITRA MPC; a point below it means less delay, a red point above it means more. Versions 1 to 12 were made for road networks, so we rebuilt their decision rules for this junction. Parts that need neighbouring junctions have nothing to act on here.

Version 1 already beats SITRA MPC in twelve tests, but it collapses in T8 ({F:v1}): it releases a queue only if all of it fits on the exit road, and 25 vehicles do not fit into 20 places. Version 2 repairs this and ten other faults ({F:v2}), yet it changes too often and becomes slower at high demand.

PAIR v1 version_v1 v2 version_v2 :: Version 1: vehicles as blocks. T8 is 97% slower than SITRA MPC. || Version 2: eleven repairs. T8 falls from 142 to 61 s, T3 rises from 34 to 46 s.

Version 3 answers this by scoring how fast an approach empties and by staying until it is empty. This is the largest step of all ({F:v3}). Versions 4 to 6 add prediction, the rebuilding of a blind junction and real camera ranges. On one junction these three are the same controller, and they gain nothing over version 3 ({F:v4}).

PAIR v3 version_v3 v4 version_v4 :: Version 3: decides by discharge. It is faster in all fourteen tests. || Versions 4, 5 and 6: identical on a single junction.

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

# 4. Results and Discussions

## 4.1 The final version in the fourteen tests

The final version now meets the seven other controllers, test by test. Each test has four graphs. The first two show the switching of ICTM-Tetris and of SITRA MPC in the same run: a rising line is traffic coming in, a falling line is traffic going out, and the coloured strip below shows which approach has green. The third graph does the same for all eight controllers with the total queue, red while it fills and blue while it empties; each row is scaled to its own peak, which is written at the right. The fourth graph is the resulting mean delay on the unseen arrivals. Beige marks the event.

RES 1 :: T1. Low demand :: With little traffic, time is lost mainly by serving empty roads. ICTM-Tetris clears each small queue and leaves at once ({F:a1}), while SITRA MPC lets queues wait for their place in the cycle ({F:b1}). {F:c1} shows the many moments with no queue at all. The delay is 9.1 s, against 11.1 s for SOTL ({F:d1}).

RES 2 :: T2. Moderate demand :: On an ordinary day the same picture grows by one size. The queues of ICTM-Tetris return to zero again and again ({F:a2}); those of SITRA MPC often do not ({F:b2}). The peak is 11 vehicles against 14 ({F:c2}), and the lead over SOTL is 1.9 s ({F:d2}).

RES 3 :: T3. High demand :: Close to capacity every second of yellow counts. ICTM-Tetris gives longer greens than in T2 ({F:a3}). SITRA MPC still cuts its greens into pieces, and a queue of 15 builds up on B1 ({F:b3}). The total queue peaks at 14 vehicles against 18, and Cycle MP reaches 31 ({F:c3}). The lead over SOTL shrinks to 1.3 s ({F:d3}).

RES 4 :: T4. Oversaturated demand :: Now more arrives than can leave. ICTM-Tetris answers with long greens of 36 s on average ({F:a4}), SITRA MPC stays near 12 s ({F:b4}). It does not save the day: all eight rows of {F:c4} climb to the end, and 103 s per vehicle is a jam ({F:d4}). Only less traffic or more road would solve this test.

RES 5 :: T5. Step demand :: The step up at 300 s is visible in both controllers ({F:a5}, {F:b5}). After the step down at 600 s ICTM-Tetris holds 2.0 vehicles on average, SITRA MPC 4.7. It also has the lowest peak in {F:c5} and a delay of 18.8 s, against 20.3 s for SOTL ({F:d5}).

RES 6 :: T6. Surge on B1, fixed arrivals :: Without random arrivals the switching is easiest to read. Each tooth is one red and one green. During the surge ICTM-Tetris makes the teeth of B1 longer but keeps them regular ({F:a6}); SITRA MPC lets B1 grow to 12 vehicles ({F:b6}). {F:c6} shows the lowest peak, 10 vehicles, and {F:d6} a delay of 14.8 s.

RES 7 :: T7. Surge on B1, random arrivals :: The result of T6 was not luck. With random arrivals ICTM-Tetris again keeps B1 under control ({F:a7}), SITRA MPC again does not ({F:b7}). The peaks are 9 and 12 vehicles ({F:c7}), and the lead over SOTL grows to 2.1 s ({F:d7}).

RES 8 :: T8. Congested start :: All controllers begin with 50 vehicles, so this is a race downhill. ICTM-Tetris empties B1 first, because it flows fastest ({F:a8}); SITRA MPC takes turns and needs longer ({F:b8}). In {F:c8} the blue areas at the start are the race. ICTM-Tetris has the lowest delay by 1.2 s ({F:d8}), although SOTL is the first to be back to normal.

RES 9 :: T9. Incident on B1 :: Half of B1 is gone for 200 s, yet {F:a9} hardly changes, because the controller measures the slower discharge and adapts. SITRA MPC still carries the queue later ({F:b9}, {F:c9}). The delay is 16.7 s, only 2.2 s above T2, against 30.8 s for SITRA MPC ({F:d9}).

RES 10 :: T10. Exit blocked :: When the exit closes, no green can help. The queues grow slowly ({F:a10}, {F:b10}), and what counts is not filling the junction. Capacity-aware back-pressure holds back too long and reaches 21 vehicles ({F:c10}). ICTM-Tetris has the lowest delay ({F:d10}), but SOTL recovers faster. In one of the ten unseen runs its police mode took over, which the rivals do not have.

RES 11 :: T11. Platoons on B2 :: Every 60 s eight vehicles arrive at once, the steep steps of B2 in {F:a11}. ICTM-Tetris has at most two of them left when the next group comes; SITRA MPC lets the groups add up ({F:b11}). The total queue peaks at 19 against 29 vehicles ({F:c11}). The lead over SOTL is only 1.0 s ({F:d11}).

RES 12 :: T12. Frozen camera on B1 :: The B1 camera shows an old number for 300 s. ICTM-Tetris notices this, counts vehicles instead and keeps switching as before ({F:a12}). SITRA MPC survives because of its fixed cycle ({F:b12}). SOTL believes the camera: its last row in {F:c12} is one long red hill with 44 vehicles, and it falls from second to last place ({F:d12}).

RES 13 :: T13. Camera noise :: Noise makes a controller nervous. ICTM-Tetris gives 70 greens in this run ({F:a13}), because it learns the noise ({E:gain}); SITRA MPC gives 207 ({F:b13}). Actuated makes the opposite mistake, holds its greens for 23 s on average and peaks at 13 vehicles ({F:c13}). ICTM-Tetris needs 17.0 s, SOTL 20.8 s and SITRA MPC 21.1 s ({F:d13}).

RES 14 :: T14. Lamp off on B3 :: For 60 s a green on B3 has no effect. ICTM-Tetris sees that nothing moves, serves the others and clears B3 later with one long green ({F:a14}). SITRA MPC comes back to B3 sooner here, but its other queues stay longer ({F:b14}, {F:c14}). Over all runs ICTM-Tetris recovers fastest of the eight, and its delay is 16.5 s ({F:d14}).

## 4.2 Summary at SITRA Junction

{F:ball} puts the fourteen bar charts side by side. The orange bar is the shortest in every group. Actuated and SOTL come closest, and SOTL breaks out in T12.

FIG ball bar_all 6.7 :: Mean delay of the eight controllers in all fourteen tests (unseen arrivals).

{F:cheat} explains which controller is better and by how much. The column of ICTM-Tetris is pale from top to bottom, so it is never far from the best; it is the best. Every other column has at least one dark cell, a kind of day on which that controller is a bad choice.

FIG cheat heat_controllers 6.7 :: All controllers in all tests: mean delay in seconds. Colour: delay divided by the best controller in that test. Bold: best.

A result can also come from tuning too closely to the test data. {F:over} checks this. Arrivals never used for tuning give the same first place, 26.2 s against 26.8 s. {F:polar} shows where the gain over SITRA MPC comes from: it is about half at high demand and smallest with camera noise.

PAIR over overall_dumbbell polar polar_fingerprint :: Mean delay over all tests, on unseen and on tuning arrivals. || Delay relative to SITRA MPC (100%) in each test. Closer to the centre is better.

## 4.3 SITRA Junction in SUMO

So far the judge was our own circuit. We now repeat the comparison with single vehicles. All eight controllers decide live on a SUMO model of the junction, with the ten unseen arrival patterns. T9 and T10 are left out, because this SUMO model does not change road capacities.

FIG hlive heat_live 6.7 :: SITRA Junction in SUMO: mean delay in seconds in twelve tests. Colour: delay divided by the best controller in that test. Bold: best.

{F:hlive} confirms the main result: ICTM-Tetris has the lowest mean delay in all twelve tests. But the lead is smaller. In T1, T3 and T6 it is below one second, and it wins 87 of the 120 single runs.

{F:blive} shows what moved. ICTM-Tetris stays where it was, 28.4 s against 27.6 s in the circuit. SITRA MPC and Max-Pressure become faster, as Section 2.4 predicted, and SITRA MPC is now second with 33.1 s, ahead of Actuated with 36.0 s. The circuit was therefore too hard on SITRA MPC. The gain of ICTM-Tetris over it is 14% in SUMO, not 37% as in the circuit for the same twelve tests.

FIG blive bar_live 6.7 :: Mean delay of the same twelve tests in the circuit model and in SUMO.

## 4.4 Coimbatore in SUMO: 333 signals

One junction is not a city. {F:smap} is the road network of Coimbatore from OpenStreetMap with 333 signals. Only 23 of them are marked in OpenStreetMap; the other 310 are assumed where main roads meet. We used the Avinashi Road corridor and the full city, each with seven events: a normal peak, an accident, heavy rain, a festival, a VIP closure, a power failure and a camera failure. The controller here is version 13, which has the rules for networks.

FIG smap map_sumo 6.5 :: Road network of Coimbatore used in SUMO, drawn from OpenStreetMap data.

On the corridor ({F:ncor}) ICTM-Tetris loses 423 s per vehicle, 13% less than Max-Pressure. It may call police officers to a dark signal, which the rivals cannot. Without them the lead is 7%, which is the fairer number. In the full city ({F:ncity}) the lead over Actuated is 32%. Max-Pressure, the best rival on the corridor, ends in gridlock there. The corridor also has one exception: in the festival surge Max-Pressure is slightly better, with 647 against 664 s.

PAIR ncor net_corridor ncity net_city :: Avinashi Road corridor in SUMO, peak demand: mean of seven events. || Full city in SUMO, 333 signals: mean of seven events.

These are heavy situations. Only about half of all trips in the city finish within the 90 minutes, whichever controller is used.

## 4.5 The public RESCO networks

Coimbatore was also the network on which we developed the city rules. The last step uses networks that we did not choose, the eight RESCO benchmarks [@ault2021resco] from Cologne, Ingolstadt and two artificial grids. {F:resco} shows a mixed but useful picture. ICTM-Tetris is best on four networks, level with Max-Pressure on one, and behind on three. On ingolstadt7 the loss is large, 63% behind Actuated.

FIG resco heat_resco 6.5 :: RESCO benchmark: mean delay in seconds (five runs). Colour: delay divided by the best on that network. Bold: best.

## 4.6 Limitations

1. All results come from simulation. Demand, capacities and most of the city signals are assumed, so counts at SITRA Junction are the first thing to do next.
2. The circuit has one lane group per approach, no pedestrians and no start-up loss, and it is too strict with very short greens.
3. The settings were tuned on the same fourteen tests. The unseen runs use new arrivals, not new kinds of tests.
4. ICTM-Tetris has the lowest delay but not always the fastest recovery.
5. Versions 1 to 12 were rebuilt for one junction, so their results in Section 3.5 do not describe how they behave on a network.
6. The final version was tested in SUMO only at SITRA Junction. The corridor, the city and RESCO used version 13.

# 5. Conclusions

We modelled SITRA Junction as a circuit and showed that its voltages behave like the queues, first against the equations and then against single vehicles. On the circuit our first controller, SITRA MPC, lost to a simple actuated signal, because it was tied to a cycle and trusted its cameras. ICTM-Tetris removed both weaknesses. It took fourteen versions, and several of them were steps back. With single vehicles in SUMO, SITRA MPC did better than Actuated, but ICTM-Tetris stayed ahead of both.

The final controller was tested on three levels. At SITRA Junction it is the best of eight controllers in all fourteen tests of the circuit, with 15% less delay than the best rival, and in all twelve tests in SUMO, with 14% less. In Coimbatore it leads by 7 to 13% on the corridor and by 32% in the full city. On the foreign RESCO networks it wins four of eight. It is not the best everywhere, but it stays good when a camera freezes, a lamp fails or an exit is blocked. The next step is to count the traffic at SITRA Junction, repeat the tests with those numbers and prepare a trial on the road.

# References

::: {#refs}
:::
