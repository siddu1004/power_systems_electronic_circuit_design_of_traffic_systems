# Abstract

In this work we model SITRA Junction in Coimbatore as an electrical circuit in Simscape, where the queue on each road is the voltage of a capacitor and a green signal is a closed switch. The capacitor voltages follow the traffic model within 8.7 µV. When we compared the circuit with single vehicles in the traffic simulator SUMO, the median correlation was 0.92. We used this model to test signal controllers in fourteen cases, ranging from light traffic to a failed signal lamp. Our first controller, SITRA MPC, turned out to be slower than a common vehicle-actuated signal in thirteen of them. This led us to develop ICTM-Tetris, which treats vehicles as weighted blocks and chooses the approach that fits best at that moment. After fourteen versions it has the lowest mean delay of eight controllers in all fourteen cases, 26.2 s per vehicle against 30.9 s for the best rival. In SUMO it is still first at the junction, although the lead is smaller (28.4 against 33.1 s), and it also leads on the Avinashi Road corridor and in the city network with 333 signals. On eight public RESCO networks it wins four, ties one and loses three. All results come from simulations with assumed demand and lane capacities.

**Keywords:** traffic signal control, equivalent circuit, model predictive control, actuated control, Simscape, SUMO, RESCO

# 1. Introduction

Most signals in Indian cities still run on fixed times, even though the traffic in front of them changes all the time. Several better methods are known. Webster's plan calculates the best fixed times [@webster1958], actuated signals react to detectors [@fhwa2008timing], and max-pressure control gives green to the approach with the largest pressure [@varaiya2013maxpressure]. What we could not tell from these works was how well each method holds up when a lane is blocked, a camera freezes or a lamp fails at a junction like ours.

We therefore set out to design a controller for one real junction that keeps the delay low on normal days and still works when something goes wrong. {F:flow} shows the steps we followed. We first modelled the junction as a circuit and checked that the circuit behaves like traffic. After that we fixed fourteen tests, so that every controller would face the same conditions. SITRA MPC was the first controller we tried. Since it did not do well enough, we developed ICTM-Tetris, improved it version by version, and finally tried it on larger road networks.

FIG flow flow_approach 6.7 :: Method of approach. Each version of ICTM-Tetris goes back to the same fourteen tests.

# 2. System Considered

## 2.1 The junction

The work starts from the junction in the first box of {F:flow}. SITRA Junction ({F:map}) is on Avinashi Road, where the Kalapatti side road and the airport road meet the main road. We model only the signal at ground level and not the flyover above it.

The three approaches in {F:map} share one signal and one exit, so only one of them can be green at a time, and each change costs 3 s of yellow. We took the capacities as 2340, 1260 and 900 vehicles per hour for B1, B2 and B3, and 1620 for the exit B4. These are assumed values, as we have no counts from the site. With these numbers the exit is the bottleneck, because a long green on B1 can fill it faster than it empties.

FIG map map_sitra 5.0 :: SITRA Junction, redrawn from OpenStreetMap [@haklay2008osm]. Three approaches (B1 Hope College, B2 Kalapatti, B3 Airport Road) share one exit, B4 towards Goldwins.

## 2.2 Mathematical model

To work on this junction as electrical engineers, we replaced each traffic quantity by a circuit quantity, as listed in {T:lang}. Circuit models of road traffic have been used before [@tolmachev2019circuits]. In our case the same circuit also serves as the test bench for the controllers.

| Traffic | Circuit | Scale |
|---|---|---|
| Queue on an approach | Voltage of a capacitor | 1 vehicle = 1 V on 1 F |
| Arriving vehicles | Current source | 3600 vehicles/h = 1 A |
| Green signal | Closed switch (MOSFET) | gate = 1 |
| Yellow | Dead time | all gates = 0 for 3 s |

TAB lang :: The same junction in the two languages.

Using this table, the queue on approach $i$ follows Kirchhoff's current law, {E:kcl}, and the exit receives whatever the three approaches release, {E:exit}:

EQ kcl :: C\,\frac{dv_i}{dt}=a_i-g_i\,d_i,\qquad d_i=\mathrm{min}\left(s_i,\frac{v_i}{\Delta t}\right),\qquad i=1,2,3

EQ exit :: C\,\frac{dv_4}{dt}=\sum_{i=1}^{3} g_i\,d_i-d_4

Here $v_i$ is the queue, $a_i$ the arrival rate, $s_i$ the capacity and $g_i$ the gate, which is 1 for green. The equations work with rates per second, while in the text we give them in vehicles per hour, as is common in traffic engineering. Since charge is continuous, the model can also hold a fraction of a vehicle. Two greens at the same time would correspond to a short circuit, so {E:excl} has to hold at every instant:

EQ excl :: g_1+g_2+g_3\le 1

The controller can only choose $g_i$. We compare controllers by the mean delay in {E:delay}, which is the total waiting time divided by the number of vehicles $N$ that arrived. Only the three approaches are counted, not the exit road.

EQ delay :: D=\frac{1}{N}\int_0^{T}\left(v_1+v_2+v_3\right)dt

## 2.3 The model in Simscape

We then built {E:kcl} to {E:excl} with physical components in Simscape. {F:top} shows the top level of this model, `SITRA_S5_Physical.slx`, where the arrivals, gates and capacities enter from the left. Layer A represents the traffic, and Layer B is the electronics that would switch the real lamps.

FIG top model_top 6.5 :: Top level of the Simscape model, redrawn for reading. The two pictures inside are the original diagrams of {F:rt} and {F:rp}.

{F:rt} shows Layer A as it looks in MATLAB. The three capacitors C_B1 to C_B3 store the queues, and C_B4 stores the vehicles on the exit road. Layer B, shown in {F:rp}, is the path from the 230 V mains to the signal heads. Since both diagrams are large and not easy to follow, {F:traffic} and {F:power} show the same circuits in a simple form.

LAND rt real_traffic 9.1 :: Original Simscape diagram of Layer A, the traffic equivalent circuit, exported from MATLAB.

LAND rp real_power 10.1 :: Original Simscape diagram of Layer B, the power path with its control and protection, exported from MATLAB.

In {F:traffic}, each arrival source charges its capacitor. While a gate is on, a departure source moves charge from that capacitor to the B4 node. The lower part of the figure calculates the departures of {E:kcl}, and the interlock makes sure that {E:excl} is never violated.

FIG traffic schematic_traffic 5.6 :: Simple equivalent of {F:rt}. Orange tags with the same name are connected. The clamp on the exit queue, not active by default, and the logging blocks are left out.

The gates in {F:traffic} are only signals inside the model. In {F:power} they switch real power: a rectifier and a buck converter [@erickson2020] produce a 24 V bus, and three MOSFETs feed the signal heads. Before a gate signal reaches its MOSFET, it has to pass three protections.

FIG power schematic_power 6.3 :: Simple equivalent of {F:rp}. The bleed resistor, the minimum load and the meters are left out. Component values are design placeholders.

The simulation of Layer B gives the expected behaviour. After the start-up, the bus voltage in {F:bus} settles near 24 V, and in {F:lamp} only one lamp is on at a time.

PAIR bus power_bus lamp power_lamps :: Layer B in Simscape: voltage of the 24 V bus. || Layer B in Simscape: current in the three signal heads.

## 2.4 Does the circuit behave like traffic?

The circuit is useful for this study only if its voltages really represent the queues. We checked this in three steps.

**Step 1: the circuit against the equations.** We let SITRA MPC, the controller of Section 3.2, run the circuit through a traffic surge. {F:pv} compares the voltages of the four capacitors (lines) with the queues of the traffic model (circles), and the two cannot be told apart by eye.

FIG pv proof_voltage 6.7 :: Capacitor voltages in Simscape (lines) and queues of the traffic model (circles, every 12 s) in the surge test T6. One volt is one vehicle.

The difference, plotted in {F:pe}, stays below 1.3 µV, which corresponds to about a millionth of a vehicle. To make sure that this was not true for one run only, we repeated the check with all eight controllers of this paper in eight tests ({F:pr}). The largest error we found was 8.7 µV.

PAIR pe proof_error pr proof_runs :: Largest error of the four capacitors in the run of {F:pv}. || Largest error in µV of 64 Simscape runs: eight controllers in eight tests.

**Step 2: the circuit against the logic of a queue.** {F:ps} zooms into one red and one green of {F:pv}. During red the voltage rises by 0.30 V per second, which corresponds exactly to the 1080 vehicles per hour that arrive. During green it falls by 0.35 V per second, or 1260 vehicles per hour, since 2340 leave while 1080 still arrive. So a rising line means that traffic is coming in, and a falling line means that it is going out. {F:pc} shows that no vehicle gets lost on the way, because the charge that came in equals the charge that left plus the charge that is still stored.

PAIR ps proof_slope pc proof_charge :: One red and one green on B1. The slope is the net flow of vehicles. || Charge balance of the whole circuit. 172 C come in, 167.6 C leave and 4.4 C are still stored (1 C is one vehicle).

**Step 3: the circuit against single vehicles.** We have no field counts, so for an independent check we used SUMO [@lopez2018sumo], which moves every vehicle with its own driver. Both models were given the same arrivals and the same greens, and we adjusted only the discharge rate of the drivers to match our capacities. As {F:pt} shows, the queue rises and falls together in the two models.

PAIR pt proof_sumo_time pm proof_sumo_scatter :: Queue in the circuit and in SUMO, with the same arrivals and greens (SITRA MPC, T6). || Mean queue of 44 runs in tests T1 to T8. On the dashed line both models agree.

Over 44 runs the median correlation is 0.92 (lowest 0.59), and most points in {F:pm} lie close to the line. For ICTM-Tetris the mean queue is almost the same, 11.6 vehicles in the circuit and 11.7 in SUMO. For SITRA MPC the circuit gives 18.0 vehicles but SUMO only 13.1. We think the reason is that this controller gives many greens of only a few seconds. A real vehicle can still slip through in that time, while the circuit lets only a fraction of a vehicle pass. For this reason we also test all controllers in SUMO later (Section 4.3). Apart from this limit, we consider the circuit a usable traffic model of the junction, but it still has to be compared with real counts.

# 3. Proposed Approach

## 3.1 The fourteen test cases

With the model checked, we needed test conditions that are fair to every controller. The tests go from normal days to broken equipment. The graphs in this section show only what happens to the junction, and not how a controller reacts to it. The bars are the vehicles of one run, counted every 30 s. Except in T6, the arrivals are random. Five patterns were used to tune the controllers and ten unseen patterns to check them, and the delays we quote are for the unseen patterns unless stated otherwise.

{T:cases} lists all the cases. The arrivals are generated, again because there are no field counts, and B1, B2 and B3 share the demand roughly as 10:7:5.

| Group | Case | What happens |
|---|---|---|
| Steady demand | T1 to T4 | 540, 900, 1260 and 1800 vehicles/h |
| Congestion | T5 | Demand steps 540, 1260, 900 vehicles/h |
| | T6, T7 | B1 surge from 360 to 1080 vehicles/h, 200 to 400 s |
| | T8 | Start with 50 vehicles in the queue |
| Disturbance or fault | T9 | B1 capacity halved, 200 to 400 s |
| | T10 | Exit capacity reduced by 80%, 200 to 350 s |
| | T11 | Eight vehicles on B2 every 60 s, 200 to 500 s |
| | T12 | B1 camera frozen, 200 to 500 s |
| | T13 | Noise on all cameras, whole run |
| | T14 | B3 lamp off, 300 to 360 s |

TAB cases :: The fourteen cases.

**Steady demand (T1 to T4).** We start with constant demand, to see how much traffic the junction can take. T1 and T2 stay far below the exit capacity ({F:t1}, {F:t2}).

PAIR t1 test_T01 t2 test_T02 :: T1, low demand: 540 vehicles/h on average, one third of the exit limit. || T2, moderate demand: 900 vehicles/h, an ordinary day.

T3 comes close to the limit, and T4 goes beyond it ({F:t3}, {F:t4}). In T4 more vehicles arrive than can leave, so the queues will grow with any controller, and the only question is how fast.

PAIR t3 test_T03 t4 test_T04 :: T3, high demand: 1260 vehicles/h, 78% of the exit capacity. || T4, oversaturated: 1800 vehicles/h, 111% of the exit capacity.

**Congestion (T5 to T8).** In practice the demand changes during the day. T5 therefore steps between the levels above ({F:t5}), and T6 triples the traffic on B1 alone for 200 s ({F:t6}).

PAIR t5 test_T05 t6 test_T06 :: T5, step demand: 540, 1260 and 900 vehicles/h, 300 s each. || T6, surge on B1 with fixed arrivals, from 360 to 1080 vehicles/h.

T7 repeats this surge with random arrivals, so that we can see whether a good result in T6 was only luck ({F:t7}). In T8 the congestion is already there at the start, with 50 vehicles waiting ({F:t8}).

PAIR t7 test_T07 t8 test_T08 :: T7, the same surge with random arrivals (one run). || T8, congested start: queues at time zero.

**Disturbances on the road (T9 to T11).** From here on the demand is moderate, as in T2, and a disturbance is added. In T9 half of B1 is blocked ({F:t9}), and in T10 the common exit is almost closed ({F:t10}).

PAIR t9 test_T09 t10 test_T10 :: T9, incident on B1: half of its capacity is lost for 200 s. || T10, exit blocked: B4 keeps 20% of its capacity for 150 s.

In T11 the vehicles on B2 arrive in groups, as they would from an upstream signal ({F:t11}). The last three tests are about the equipment and not the road. In the first of them, the B1 camera keeps showing an old number ({F:t12}).

PAIR t11 test_T11 t12 test_T12 :: T11, platoons on B2: eight vehicles every 60 s. || T12, frozen camera on B1: it shows 2 vehicles for 300 s, whatever the true queue is.

**Faulty equipment (T12 to T14).** After the frozen camera of {F:t12}, T13 adds an error of about two vehicles to every camera reading ({F:t13}). In T14 the B3 lamp stays off even though the controller asks for green ({F:t14}).

PAIR t13 test_T13 t14 test_T14 :: T13, camera noise with a standard deviation of 2 vehicles. || T14, B3 lamp off for 60 s: the queue waits until the green returns.

## 3.2 First algorithm: SITRA MPC

Our first controller, SITRA MPC, works in a cycle of 63 s. After the three yellows, 54 s of green are left, and these are divided within the limits of {E:mpcc}:

EQ mpcc :: G_1+G_2+G_3=54\ \mathrm{s},\qquad 12\le G_i\le 30\ \mathrm{s}

Each approach first gets 12 s. The remaining 18 s are given out one by one to the approach with the highest score in {E:mpcs}. This score grows with the queue and with the expected arrivals $\hat a_i$, and the constant $b_i$ protects the two side roads. We should mention that this is a fast greedy rule inside the limits of a predictive design, and not a full optimiser.

EQ mpcs :: \sigma_i=v_i+10\,\hat a_i+b_i,\qquad \sigma_i\leftarrow 0.985\,\sigma_i\text{  after each second received}

{F:scar} shows all fourteen tests of SITRA MPC in one heat map. In most tests the dark patches after an event fade again, which means that the controller recovers. In T3 and T4 they do not. For T4 this is expected, but T3 is below the exit capacity, so there the controller is wasting green time.

FIG scar sitra_carpet 6.7 :: SITRA MPC in all fourteen tests: total queue on B1 to B3 over time (mean of the tuning runs). Darker is longer. T6 and T7 last 600 s.

## 3.3 SITRA MPC against other algorithms

To judge these results we need other controllers to compare with. {F:riv} compares SITRA MPC with six known methods: Webster [@webster1958], Actuated [@fhwa2008timing], Max-Pressure [@varaiya2013maxpressure], SOTL [@gershenson2005sotl], Cycle MP [@anderson2018cycle] and capacity-aware back-pressure [@gregoire2015capacity]. Green cells are better than SITRA MPC and red cells are worse.

FIG riv heat_rivals 6.7 :: SITRA MPC and six other algorithms: mean delay in seconds. Colour: delay divided by that of SITRA MPC. Bold: best of the seven.

In {F:riv} the columns of Actuated and SOTL are almost completely green. We looked more closely at Actuated, because it is a simple signal that many cities already use. {F:sact} shows that SITRA MPC is slower than it in thirteen tests, by 29 to 59%. SITRA MPC is better only in T13, where the noise makes the actuated signal wait for vehicles that are not there. These are results from the circuit. In SUMO, with single vehicles, SITRA MPC does better, as we show in Section 4.3.

FIG sact sitra_vs_actuated 6.7 :: Mean delay of SITRA MPC and of the actuated signal. The label is the extra delay of SITRA MPC; red marks the one test it wins.

## 3.4 The new algorithm: ICTM-Tetris

{F:sact} showed us that a simple actuated signal was better than our own controller, and we asked why. We found two reasons. SITRA MPC divides a fixed cycle, so even an empty road gets its 12 s, and it believes every camera reading. We kept the junction, the circuit, the interlock and the tests, and changed only the way the controller decides. ICTM-Tetris has no cycle; ICTM stands for Intra-City Traffic Management. Every second it asks which approach fits best right now. The second part of the name comes from the game: the vehicles are weighted blocks, giving green is like placing a piece, and the exit road is the space that must not fill up.

The full algorithm is shown in {F:algo} and runs once per second. The left side works out the actual state of the junction, and the right side takes the decision.

FIG algo flow_algorithm 6.05 :: Flowchart of ICTM-Tetris (final version). Orange: learning and choosing. Yellow: decisions. The police mode, which was made for city networks, is not drawn.

The box "Score every approach" in {F:algo} stands for {E:score}. Here $V_i$ is the weight of the queue (0.4 per car), $\hat s_i$ the measured discharge rate, $w_i$ the time since the last green, $p$ the alarm level of the exit and $f$ how full the exit is. The factor $\mu(f)$ holds traffic back when the exit is more than 30% full.

EQ score :: S_i=\hat s_i\,V_i\,(1+0.02\,w_i)\,(1-p)\,(1-f^2)\,\mu(f)

The box "Correct it with the camera" uses the gain in {E:gain}, where $\hat R$ is the camera noise learned from past errors [@mehra1970] and $Q$ the uncertainty of the count. In this way a clean camera is trusted much more than a noisy one. The "extension" is allowed when {E:clr} says that the queue will clear within 25 s more, where $\hat a_i$ is now the learned arrival rate:

EQ gain :: K=\frac{\sqrt{Q^2+4Q\hat R}-Q}{2\hat R},\qquad 0.15\le K\le 0.6

EQ clr :: T_c=\frac{v_i}{\hat s_i-\hat a_i}

The final settings are given in {T:set}, together with the version in which each of them was introduced.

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

We did not arrive at the algorithm of {F:algo} in one step. It took fourteen versions, and {T:ver} gives the main change in each one. The graphs after the table show how much each change helped.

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

Every version in {T:ver} was run on the same fourteen tests as SITRA MPC. In the graphs, the blue line is SITRA MPC. A point below the line means less delay, and a red point above it means more. Versions 1 to 12 were originally written for road networks, so we rebuilt their decision rules for this junction. The parts that need neighbouring junctions have no effect here.

Version 1 already beats SITRA MPC in twelve tests, but it fails badly in T8 ({F:v1}). It releases a queue only if all of it fits on the exit road, and 25 vehicles do not fit into 20 places. Version 2 repairs this and ten other faults ({F:v2}), but it changes the signal too often and becomes slower at high demand.

PAIR v1 version_v1 v2 version_v2 :: Version 1: vehicles as blocks. T8 is 97% slower than SITRA MPC. || Version 2: eleven repairs. T8 falls from 142 to 61 s, T3 rises from 34 to 46 s.

In version 3 we scored each approach by how fast it empties, and kept the green until the road was empty. This gave the largest improvement of all ({F:v3}). Versions 4 to 6 add prediction, a way to rebuild the queue at a junction without a camera, and real camera ranges. On a single junction these three behave as the same controller, and they gain nothing over version 3 ({F:v4}).

PAIR v3 version_v3 v4 version_v4 :: Version 3: decides by discharge. It is faster in all fourteen tests. || Versions 4, 5 and 6: identical on a single junction.

Version 7 was tuned for the city. It plans its greens and promises that nobody waits over 120 s, and at our junction this costs 4 s of extra delay ({F:v7}). Version 8 adds back-pressure from the exit road, which changes almost nothing here ({F:v8}).

PAIR v7 version_v7 v8 version_v8 :: Version 7: city rules and a waiting-time promise. || Version 8: back-pressure. Its mean differs from version 7 by less than 0.1 s.

Version 9 sets the green from the mean and spread of the queues, and it is the slowest since version 2 ({F:v9}). In version 10 the minimum green can shrink when it is wasted, which helps most in light traffic ({F:v10}).

PAIR v9 version_v9 v10 version_v10 :: Version 9: green from queue statistics. || Version 10: self-adjusting minimum green. T1 falls to 10.0 s.

In version 11 we put all the parts together with a Kalman filter, but having more parts did not make it better ({F:v11}). Version 12 drops the statistical green of version 9 and learns the discharge rate instead ({F:v12}).

PAIR v11 version_v11 v12 version_v12 :: Version 11: all parts together. || Version 12: without the statistical green.

For version 13 we went back to the junction rules of version 3 and kept the useful parts of versions 7 to 12 ({F:v13}). Version 14 also learns the arrivals and the camera noise. The gain is small except in T13, the test it was meant for, where the delay falls from 19.2 to 17.3 s ({F:v14}).

PAIR v13 version_v13 v14 version_v14 :: Version 13: the best parts of versions 3 to 12. || Version 14: learns arrivals and camera noise.

The final version changes two settings of version 14. The maximum green becomes 50 s, and a road is counted as empty a little later ({F:vf}). {F:vbar} compares the means of all versions. The progress was not steady, and versions 7 to 11 were even slower than the actuated signal. We still show them, because they explain why some parts are missing in the final controller.

FIG vf version_final 3.6 :: Final version. It is faster than SITRA MPC in every test, by 19 to 47%.

FIG vbar bar_versions 6.7 :: Mean delay over the fourteen tests, from SITRA MPC to the final version. Bars and numbers: unseen arrivals. Circles: tuning arrivals.

{F:vheat} gives the same comparison for every single test. The final version is the best in twelve of them. Version 3 is still better in T4 by 0.4 s, and versions 13 and 14 are better in T6 by 0.4 s.

FIG vheat heat_versions 6.7 :: All versions in all tests: mean delay in seconds. Colour: delay divided by the best version in that test. Bold: best version.

# 4. Results and Discussions

## 4.1 The final version in the fourteen tests

In this section we compare the final version with the seven other controllers, one test at a time. There are four graphs for each test. The first two show how ICTM-Tetris and SITRA MPC switch in the same run. A rising line is traffic coming in, a falling line is traffic going out, and the coloured strip below shows which approach has green. The third graph shows the total queue for all eight controllers, in red while it fills and in blue while it empties. Each row is scaled to its own peak, which is written at the right. The fourth graph gives the mean delay on the unseen arrivals. The beige area marks the event.

RES 1 :: T1. Low demand :: When there is little traffic, most of the delay comes from giving green to empty roads. ICTM-Tetris clears each small queue and moves on ({F:a1}), while with SITRA MPC the queues have to wait for their turn in the cycle ({F:b1}). In {F:c1} there are many moments with no queue at all. ICTM-Tetris has a delay of 9.1 s, and SOTL is next with 11.1 s ({F:d1}).

RES 2 :: T2. Moderate demand :: The behaviour is similar to T1, only with longer queues. With ICTM-Tetris the queues keep returning to zero ({F:a2}), which often does not happen with SITRA MPC ({F:b2}). The peak is 11 vehicles against 14 ({F:c2}), and the lead over SOTL is 1.9 s ({F:d2}).

RES 3 :: T3. High demand :: At this demand the junction is close to its capacity, so the time lost in yellow matters more. ICTM-Tetris gives longer greens than in T2 ({F:a3}). SITRA MPC still splits its greens into short pieces, and a queue of 15 builds up on B1 ({F:b3}). The total queue peaks at 14 vehicles against 18, while Cycle MP reaches 31 ({F:c3}). The lead over SOTL is down to 1.3 s ({F:d3}).

RES 4 :: T4. Oversaturated demand :: Here more vehicles arrive than can leave. ICTM-Tetris responds with long greens of 36 s on average ({F:a4}), while SITRA MPC stays near 12 s ({F:b4}). This helps, but it does not solve the problem. The queue grows until the end for all eight controllers ({F:c4}), and 103 s per vehicle is still a jam ({F:d4}). Only less traffic or a wider road would solve this case.

RES 5 :: T5. Step demand :: Both controllers feel the step up at 300 s ({F:a5}, {F:b5}). After the step down at 600 s, ICTM-Tetris holds 2.0 vehicles on average and SITRA MPC 4.7. ICTM-Tetris also has the lowest peak in {F:c5}, and its delay is 18.8 s against 20.3 s for SOTL ({F:d5}).

RES 6 :: T6. Surge on B1, fixed arrivals :: The arrivals are not random in this test, so the switching is easy to read, and each tooth in the graph is one red and one green. During the surge ICTM-Tetris makes the teeth of B1 longer but keeps them regular ({F:a6}). With SITRA MPC the queue on B1 grows to 12 vehicles ({F:b6}). ICTM-Tetris has the lowest peak, 10 vehicles ({F:c6}), and a delay of 14.8 s ({F:d6}).

RES 7 :: T7. Surge on B1, random arrivals :: With random arrivals we see the same behaviour as in T6. ICTM-Tetris keeps the queue on B1 short ({F:a7}) and SITRA MPC does not ({F:b7}). The total queues peak at 9 and 12 vehicles ({F:c7}). The lead over SOTL is 2.1 s, larger than in T6 ({F:d7}).

RES 8 :: T8. Congested start :: All controllers begin with 50 vehicles, so this test shows how quickly each one can clear them. ICTM-Tetris empties B1 first, because it flows fastest ({F:a8}). SITRA MPC takes the roads in turns and needs longer ({F:b8}). The blue areas at the start of {F:c8} show this clearing phase. ICTM-Tetris has the lowest delay by 1.2 s ({F:d8}), although SOTL is the first to get back to normal.

RES 9 :: T9. Incident on B1 :: B1 loses half of its capacity for 200 s, but there is hardly any change in {F:a9}, because the controller measures the slower discharge and adapts to it. SITRA MPC still carries a longer queue afterwards ({F:b9}, {F:c9}). The delay of ICTM-Tetris is 16.7 s, only 2.2 s more than in T2, against 30.8 s for SITRA MPC ({F:d9}).

RES 10 :: T10. Exit blocked :: When the exit is nearly closed, giving green does not help much. The queues grow slowly ({F:a10}, {F:b10}), and the important thing is not to fill the junction. Capacity-aware back-pressure holds the traffic back for too long and reaches 21 vehicles ({F:c10}). ICTM-Tetris has the lowest delay ({F:d10}), but SOTL recovers faster. We also note that in one of the ten unseen runs the police mode of ICTM-Tetris took over, which the other controllers do not have.

RES 11 :: T11. Platoons on B2 :: Every 60 s eight vehicles arrive together, which gives the steep steps of B2 in {F:a11}. ICTM-Tetris has at most two of them left when the next group comes, while with SITRA MPC the groups add up ({F:b11}). The total queue peaks at 19 against 29 vehicles ({F:c11}). SOTL is close behind in this test, with a gap of only 1.0 s ({F:d11}).

RES 12 :: T12. Frozen camera on B1 :: The B1 camera shows the same old number for 300 s. ICTM-Tetris notices this, counts the vehicles instead and keeps switching as before ({F:a12}). SITRA MPC gets through because its cycle is fixed ({F:b12}). SOTL trusts the camera, and its queue grows to 44 vehicles in the last row of {F:c12}. It drops from second place in most tests to the last place here ({F:d12}).

RES 13 :: T13. Camera noise :: With noisy cameras a controller can easily switch too often. ICTM-Tetris gives 70 greens in this run ({F:a13}), because it learns the noise ({E:gain}), while SITRA MPC gives 207 ({F:b13}). Actuated has the opposite problem. It holds its greens for 23 s on average, and its queue peaks at 13 vehicles ({F:c13}). The delays are 17.0 s for ICTM-Tetris, 20.8 s for SOTL and 21.1 s for SITRA MPC ({F:d13}).

RES 14 :: T14. Lamp off on B3 :: For 60 s a green on B3 has no effect. ICTM-Tetris sees that nothing moves, serves the other roads and clears B3 later with one long green ({F:a14}). In this run SITRA MPC returns to B3 sooner, but its other queues stay longer ({F:b14}, {F:c14}). Over all runs ICTM-Tetris recovers the fastest of the eight, and its delay is 16.5 s ({F:d14}).

## 4.2 Summary at SITRA Junction

{F:ball} brings the fourteen bar charts together. ICTM-Tetris, the orange bar, is the shortest in every group. Actuated and SOTL come closest to it, except for SOTL in T12.

FIG ball bar_all 6.7 :: Mean delay of the eight controllers in all fourteen tests (unseen arrivals).

The heat map in {F:cheat} shows by how much the controllers differ. The ICTM-Tetris column is pale from top to bottom because it is the best in every test. Each of the other controllers has at least one test in which it is clearly weaker, for example Actuated in T13 and SOTL in T12.

FIG cheat heat_controllers 6.7 :: All controllers in all tests: mean delay in seconds. Colour: delay divided by the best controller in that test. Bold: best.

A good result can also come from tuning too closely to the test data, so we checked this in {F:over}. ICTM-Tetris is first on the arrivals that were never used for tuning as well, with 26.2 s against 26.8 s on the tuning arrivals. {F:polar} shows how the gain over SITRA MPC is spread over the tests. It is about half at high demand and smallest with camera noise.

PAIR over overall_dumbbell polar polar_fingerprint :: Mean delay over all tests, on unseen and on tuning arrivals. || Delay relative to SITRA MPC (100%) in each test. Closer to the centre is better.

## 4.3 SITRA Junction in SUMO

Up to this point all results came from our own circuit, so we repeated the comparison with single vehicles. All eight controllers decide live on a SUMO model of the junction, using the ten unseen arrival patterns. We left out T9 and T10, because this SUMO model does not change road capacities.

FIG hlive heat_live 6.7 :: SITRA Junction in SUMO: mean delay in seconds in twelve tests. Colour: delay divided by the best controller in that test. Bold: best.

ICTM-Tetris again has the lowest mean delay in all twelve tests ({F:hlive}), but its lead is smaller than before. In T1, T3 and T6 it is less than one second. Counting single runs, ICTM-Tetris is the best in 87 of the 120.

{F:blive} compares the two models. ICTM-Tetris hardly changes, with 28.4 s in SUMO against 27.6 s in the circuit. SITRA MPC and Max-Pressure are faster in SUMO, which agrees with what we saw in Section 2.4. SITRA MPC is now second with 33.1 s, ahead of Actuated with 36.0 s. This means that our circuit was too hard on SITRA MPC. For the same twelve tests, the gain of ICTM-Tetris over it is 14% in SUMO and not 37% as in the circuit.

FIG blive bar_live 6.7 :: Mean delay of the same twelve tests in the circuit model and in SUMO.

## 4.4 Coimbatore in SUMO: 333 signals

After the single junction we moved to a whole network. {F:smap} is the road network of Coimbatore from OpenStreetMap with 333 signals. Only 23 of them are marked in OpenStreetMap, and we assumed the other 310 where main roads meet. We tested the Avinashi Road corridor and the full city, each with seven events: a normal peak, an accident, heavy rain, a festival, a VIP closure, a power failure and a camera failure. The controller used here is version 13, which has the rules for networks.

FIG smap map_sumo 6.5 :: Road network of Coimbatore used in SUMO, drawn from OpenStreetMap data.

On the corridor ({F:ncor}) the time loss with ICTM-Tetris is 423 s per vehicle, 13% less than with Max-Pressure. However, ICTM-Tetris may call police officers to a dark signal, which the other controllers cannot do. Without them the lead is 7%, and we consider this the fairer number. There is also one event, the festival surge, where Max-Pressure is slightly better, with 647 against 664 s. In the full city ({F:ncity}) the lead over Actuated is 32%. Max-Pressure, the best rival on the corridor, ends in gridlock there.

PAIR ncor net_corridor ncity net_city :: Avinashi Road corridor in SUMO, peak demand: mean of seven events. || Full city in SUMO, 333 signals: mean of seven events.

The demand in these tests is heavy. With any of the controllers, only about half of all trips in the city finish within the 90 minutes.

## 4.5 The public RESCO networks

We developed the city rules on the Coimbatore network, so it is not a neutral test. For the last step we used networks that we did not choose ourselves, the eight RESCO benchmarks [@ault2021resco] from Cologne, Ingolstadt and two artificial grids. The results in {F:resco} are mixed. ICTM-Tetris is the best on four networks, level with Max-Pressure on one, and behind on three. The largest loss is on ingolstadt7, where it is 63% behind Actuated.

FIG resco heat_resco 6.5 :: RESCO benchmark: mean delay in seconds (five runs). Colour: delay divided by the best on that network. Bold: best.

## 4.6 Limitations

1. All results come from simulation. Demand, capacities and most of the city signals are assumed, so counts at SITRA Junction are the first thing to do next.
2. The circuit has one lane group per approach, no pedestrians and no start-up loss, and it is too strict with very short greens.
3. The settings were tuned on the same fourteen tests. The unseen runs use new arrivals, not new kinds of tests.
4. ICTM-Tetris has the lowest delay but not always the fastest recovery.
5. Versions 1 to 12 were rebuilt for one junction, so their results in Section 3.5 do not describe how they behave on a network.
6. The final version was tested in SUMO only at SITRA Junction. The corridor, the city and RESCO used version 13.

# 5. Conclusions

In this work we modelled SITRA Junction as a circuit and checked that its voltages behave like the queues, first against the equations and then against single vehicles. On the circuit, our first controller, SITRA MPC, was slower than a simple actuated signal because it was tied to a cycle and trusted its cameras. We developed ICTM-Tetris to remove these two weaknesses. This took fourteen versions, and some of them were worse than the ones before. In SUMO, with single vehicles, SITRA MPC did better than Actuated, but ICTM-Tetris stayed ahead of both.

We tested the controller on three levels. At SITRA Junction it is the best of eight controllers in all fourteen tests on the circuit, with 15% less delay than the best rival, and in all twelve tests in SUMO, with 14% less. In Coimbatore, version 13 leads by 7 to 13% on the corridor and by 32% in the full city. On the RESCO networks it wins four of eight, so it is not the best everywhere. At the junction, however, it keeps working well when a camera freezes, a lamp fails or an exit is blocked. As the next step we want to count the traffic at SITRA Junction, repeat the tests with those numbers and prepare a trial on the road.

# References

::: {#refs}
:::
