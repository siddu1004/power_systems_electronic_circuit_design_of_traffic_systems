# Abstract

Signal control at Indian junctions has to cope with changing demand, blocked lanes and failed sensors, yet control methods are rarely compared under all of these conditions on one verified model. This paper presents a circuit-based framework for SITRA Junction in Coimbatore, India, and a new controller, Intra-City Traffic Management with a Tetris core (ICTM-Tetris). The junction is modelled as an equivalent circuit in which the queue on each road is a capacitor voltage and a green signal is a closed switch. Two controllers are developed on it. SITRA-MPC, a rule based on model predictive control (MPC), divides a fixed cycle by queue and demand. ICTM-Tetris has no cycle; it estimates the queues every second and serves the approach with the best score. The framework includes a power-electronics twin of the junction, which consists of the traffic circuit and the power path to the signal lamps. The controllers are evaluated in fourteen tests, in the microscopic simulator Simulation of Urban MObility (SUMO), and on public networks. The capacitor voltages match the traffic model within 8.7 µV. ICTM-Tetris gives the lowest mean delay of eight controllers in all fourteen tests, 26.2 s per vehicle against 30.9 s for the best rival. In SUMO it remains first at the junction (28.4 s against 33.1 s), and on eight public networks it wins four, ties one and loses three. All results are simulations with assumed demand and lane capacities.

**Keywords:** traffic signal control, equivalent circuit, power-electronics twin, ICTM-Tetris, model predictive control, microscopic traffic simulation, SUMO

# Nomenclature

| Abbreviation | Meaning | Abbreviation | Meaning |
|---|---|---|---|
| BP | Back-pressure | MPC | Model predictive control |
| DC | Direct current | PI | Proportional-integral (controller) |
| ICTM | Intra-City Traffic Management | PWM | Pulse-width modulation |
| KCL | Kirchhoff's current law | SOTL | Self-organizing traffic lights |
| MOSFET | Metal-oxide-semiconductor field-effect transistor | SPICE | Simulation Program with Integrated Circuit Emphasis |
| MP | Max-pressure | SUMO | Simulation of Urban MObility |

| Symbol | Meaning (unit) | Symbol | Meaning (unit) |
|---|---|---|---|
| $v_i$ | Queue on road $i$ = capacitor voltage (vehicles = V) | $x_i,\ x_i^-$ | Estimated and predicted queue (vehicles) |
| $a_i,\ d_i$ | Arrival and departure rate (vehicles/s = A) | $z_i,\ n_i$ | Camera queue; detector count in 1 s (vehicles) |
| $s_i,\ g_i$ | Road capacity (vehicles/s); gate, 0 or 1 | $K,\ Q,\ \hat R$ | Camera gain; count and camera noise (vehicles²) |
| $C,\ \Delta t$ | Capacitance, 1 F; time step, 1 s | $\hat a_i,\ \hat s_i$ | Learned arrival and discharge rate (vehicles/s) |
| $D,\ N,\ T$ | Mean delay (s); vehicles arrived; test length (s) | $f,\ p$ | Fill of the exit road; exit alarm level (0 to 1) |
| $G_i,\ \sigma_i$ | Green time (s) and score in SITRA-MPC | $S_i,\ w_i,\ T_c$ | Score; time since green (s); clearing time (s) |

# 1. Introduction

Road junctions in Indian cities are often controlled with fixed signal times, while the traffic in front of them changes through the day. Several better methods are known, and reviews of them exist [@papageorgiou2003review]. Webster's plan calculates the best fixed times [@webster1958], actuated signals react to detectors [@fhwa2008timing], and max-pressure (MP) control gives green to the approach with the largest pressure [@varaiya2013maxpressure]. Model predictive control (MPC) plans the greens ahead from a queue model, and store-and-forward queue models have been used for this purpose [@aboudolas2009saf].

Two gaps motivate this work. First, these methods are often judged by their delay in normal traffic, and it remains unclear how each one behaves at a given junction when a lane is blocked, a camera freezes or a lamp fails. Second, circuit models of road traffic exist [@tolmachev2019circuits; @moyalan2025evacuation], but they are seldom joined to the electronics that would switch the lamps.

The paper makes four contributions: (1) an equivalent circuit of a real junction, verified against its equations and against single vehicles; (2) SITRA-MPC, a cyclic controller for this junction; (3) ICTM-Tetris, a controller without a cycle that estimates its own queues and detects faulty sensors, where ICTM stands for Intra-City Traffic Management; and (4) a comparison of eight controllers in fourteen tests, in single-vehicle simulation and on public networks.

{F:flow} shows the complete framework. A test supplies the arrivals and the events. The sensors pass queues and counts to one controller, which decides every second. Its decision becomes three gate signals under two fixed rules: one green at most, and 3 s of yellow. The traffic model answers with new queues, and this closes the loop. ICTM-Tetris and SITRA-MPC are therefore two alternatives in the same place, not two steps in series. The recorded arrivals and gates are then replayed in the circuit of Layer A. Layer B, the power path to the lamps, is tested separately with a scripted 0.7 s gate sequence. Evaluation spans three test beds: SITRA Junction in the MATLAB queue model (fourteen tests with circuit verification), SUMO microscopic simulation (SITRA Junction, the Avinashi Road corridor and the 333-signal Coimbatore city network), and the eight public RESCO benchmark networks. Outputs from all three test beds feed into the final comparative evaluation and conclusions.

FIG flow flow_framework 6.6 :: Framework as implemented, including the closed-loop control cycle, the two-layer electrical twin, and the three evaluation test beds (SITRA Junction, SUMO and RESCO). SUMO is Simulation of Urban MObility; SPICE is Simulation Program with Integrated Circuit Emphasis; RESCO denotes the public benchmark suite [@ault2021resco].

# 2. System Considered

## 2.1 The junction and the one-way assumption

SITRA Junction ({F:map}) lies on Avinashi Road in Coimbatore, where the Kalapatti side road and the airport road meet the main road. SITRA is used here as a place name. Only the signal at ground level is modelled, not the flyover above it.

The initial model assumes one-way traffic. Vehicles enter only on B1, B2 and B3 and leave only on B4; the opposite direction, turning flows and pedestrians are left out. This assumption is made because the signal has to settle exactly one conflict, three flows that want the same exit. It also gives every road a single direction, so that each flow can become a current. The price is that the model says nothing about the opposite traffic, which also needs green time at the real junction.

FIG map Z002 3.6 :: SITRA Junction from OpenStreetMap data [@haklay2008osm], with the modelled roads: B1 Hope College, B2 Kalapatti, B3 Airport Road and the common exit B4 towards Goldwins.

Each approach has one queue and one signal phase, so three phases share the time, and every change costs 3 s of yellow. The assumed capacities are 2340, 1260 and 900 vehicles per hour for B1, B2 and B3, and 1620 for the exit B4. No counts from the site are available. With these numbers the exit is the bottleneck, because a long green on B1 fills it faster than it empties.

## 2.2 Mathematical model

{T:lang} translates each traffic quantity of {F:map} into a circuit quantity. In this way the junction can be analysed with circuit theory, and the same circuit serves as the test bench for the controllers.

| Traffic | Circuit | Scale |
|---|---|---|
| Queue on a road | Voltage of a capacitor | 1 vehicle = 1 V on 1 F |
| Arriving vehicles | Current source | 3600 vehicles/h = 1 A |
| Green signal | Closed switch (metal-oxide-semiconductor field-effect transistor, MOSFET) | gate = 1 |
| Yellow | Dead time | all gates = 0 for 3 s |

TAB lang :: The same junction in the two languages.

With this table, the queue on approach $i$ follows Kirchhoff's current law (KCL):

EQ kcl :: C\,\frac{dv_i}{dt}=a_i-g_i\,d_i,\qquad d_i=\mathrm{min}\left(s_i,\frac{v_i}{\Delta t}\right),\qquad i=1,2,3

Here $v_i$ is the queue, $a_i$ the arrival rate, $s_i$ the capacity, $g_i$ the gate (1 for green) and $\Delta t$ = 1 s the control step. {E:kcl} says that a queue grows by what arrives and shrinks only during green, at the road capacity or by the few vehicles that are left. The exit road receives what the approaches release:

EQ exit :: C\,\frac{dv_4}{dt}=\sum_{i=1}^{3} g_i\,d_i-d_4

{E:exit} is the reason why the exit can fill up. The rates are per second in the equations and per hour in the text. Since charge is continuous, the model can hold a fraction of a vehicle. Two greens at the same time would correspond to a short circuit, so {E:excl} has to hold at every instant:

EQ excl :: g_1+g_2+g_3\le 1

A controller can only choose $g_i$. Controllers are compared by the mean delay of {E:delay}, the total waiting time on the three approaches divided by the number $N$ of vehicles that arrived during the test of length $T$:

EQ delay :: D=\frac{1}{N}\int_0^{T}\left(v_1+v_2+v_3\right)dt

## 2.3 Power-electronics twin, Layer A: the traffic circuit

{E:kcl} to {E:excl} were built with physical components in Simscape, the circuit simulator of MATLAB. {F:top} shows the top level of the model `SITRA_S5_Physical.slx` with its two layers, and {F:rt} shows Layer A in detail.

{F:traffic} explains the diagram. The capacitors C_B1 to C_B3 store the queues and C_B4 stores the vehicles on the exit road. A controlled current source charges each capacitor with the arrivals. While its gate is on, a second source moves charge to the B4 node, limited as in {E:kcl}; the voltage is sampled every second and held, as in the traffic model. An interlock block enforces {E:excl}. Three outputs have a direct traffic meaning: a voltage is a queue, a source current is a flow, and the stored energy in {E:energy} grows with the square of the queues, so it shows congestion more sharply than their sum.

EQ energy :: E=\frac{1}{2}\,C\sum_{i=1}^{3}v_i^2

PAIR top model_top traffic schematic_traffic :: Top level of the Simscape model SITRA_S5_Physical.slx (Layer A traffic circuit and Layer B power path). || Simple equivalent of Layer A. Tags with the same name are connected.

FIG rt Z026 6.3 :: Simscape diagram of Layer A, the traffic circuit (MATLAB export).

## 2.4 Power-electronics twin, Layer B: the power path

Layer B is the hardware that would carry out a green ({F:rp}, simplified in {F:power}). A transformer and a diode bridge turn the 230 V mains into a direct-current (DC) link of about 47 V. A buck converter lowers it to a 24 V bus [@erickson2020], and three MOSFETs connect the signal heads to this bus.

FIG rp Z027 6.7 :: Simscape diagram of Layer B, the power path with control and protection (MATLAB export).

FIG power schematic_power 5.4 :: Simple equivalent of {F:rp}. The bleed resistor, the minimum load and the meters are left out. All component values are design placeholders. AC is alternating current; ESR is equivalent series resistance.

The buck converter in {F:power} follows {E:buck}, where $u$ is the state of its switch, $i_L$ the inductor current, $V_{dc}$ and $V_b$ the link and bus voltages, $L$ = 2 mH, $C_o$ = 3300 µF, and $i_o$ the current drawn by the lamps, the damper and the minimum load:

EQ buck :: L\,\frac{di_L}{dt}=u\,V_{dc}-V_b,\qquad C_o\,\frac{dV_b}{dt}=i_L-i_o

The switch runs at 10 kHz with pulse-width modulation (PWM). A proportional-integral (PI) controller sets the duty ratio $\delta$ from the voltage error $e=24-V_b$, with $K_p$ = 0.03 and $K_i$ = 25:

EQ duty :: \delta=\frac{24}{V_{dc}}+K_p\,e+K_i\int e\,dt,\qquad 0\le\delta\le 0.95

This is where a controller would reach the hardware. The gate voltage of channel $i$ is on only if the controller asks for green, the interlock allows it and no protection has tripped:

EQ gate :: V_{g,i}=10\ \mathrm{V}\cdot g_i\,h\,k_{oc}\,k_{uv},\qquad h=1\text{ if }g_1+g_2+g_3\le 1\text{, otherwise }0

In {E:gate}, $k_{oc}$ and $k_{uv}$ are 1 as long as the over-current latch (2 A) and the under-voltage trip (75% of 24 V) are not active. Yellow is the state in which all three gates are zero. {F:bus} shows the response to a scripted sequence of three greens followed by a forbidden double green. After start-up, the bus stays between 22.3 and 25.9 V with a mean of 24.0 V. Each closed channel carries about 1 A, and the forbidden double green gives no current at all.

FIG bus Z031 4.3 :: Layer B in Simscape: DC link, 24 V bus and signal-head currents. The interlock blocks the double green requested at 620 ms.

This sequence lasts 0.7 s, because the converter needs steps of 20 µs. The power path was switched off during the full traffic runs. A controller driving Layer B through a whole test is thus possible by design but has not been demonstrated.

## 2.5 SPICE equivalent of the twin

Both layers were also written as SPICE netlists, so that the circuit does not depend on one program. The netlists use only elements that LTspice also provides: resistors, inductors, capacitors, switches and controlled sources. They were run in ngspice 42; a run in LTspice is still open. The values are those of the Simscape model, with small damping networks at two nodes of Layer B for numerical stability.

PAIR sa spice_layer_a sb spice_layer_b :: Layer A in SPICE (lines) and Simscape (circles), test T6 with ICTM-Tetris. || Layer B in SPICE and Simscape, scripted gate sequence.

In {F:sa} the two programs agree within 1.3 mV, or about a thousandth of a vehicle. In {F:sb} the bus has the same mean of 24.0 V after 250 ms, with a root-mean-square difference of 0.5 V. The start-up differs, probably because the limits of the PI controller are coded differently. The netlists therefore confirm the circuit equations but not the choice of components.

## 2.6 Does the circuit behave like traffic?

**Against the equations.** {F:pv} shows a full run of SITRA-MPC through a traffic surge (test T6, Section 3.1). The capacitor voltages lie on the queues of the traffic model with an error below 1.3 µV. Rising parts are red phases in which the queue fills, and falling parts are greens. {F:pc} follows the same run from the gates to the charge: 172 C arrive, 167.6 C are delivered to Goldwins and 4.4 C are still stored, so no vehicle is lost.

PAIR pv Z028 pc Z029 :: Simscape voltages and model queues in T6 under SITRA-MPC, with the error in µV. || The same run: gates, arrival currents, delivered charge and stored energy. 0.1 A = 360 vehicles/h.

To make sure that this holds in general, the check was repeated for eight controllers in eight tests ({F:pr}). The largest error of the 64 runs is 8.7 µV.

FIG pr Z113 4.9 :: Largest voltage error in µV of 64 Simscape runs. In all figures, "SITRA MPC" is SITRA-MPC, "Cycle MP" cyclic max-pressure, "Cap.-aware BP" capacity-aware back-pressure, and SOTL self-organizing traffic lights; "veh" stands for vehicles.

## 2.7 From the circuit to SUMO

{F:pr} proves only that the circuit solves its own equations. These equations know no single vehicles: there is no reaction time, no gap between cars and no lost time at the start of a green. For this reason the study moves to a second model, Simulation of Urban MObility (SUMO), an open-source microscopic simulator [@lopez2018sumo]. In SUMO every vehicle has its own driver who follows the vehicle ahead, keeps to a lane and stops at the signal.

The same junction was built in SUMO with approaches of 900 m, two lanes on B1 and one on B2 and B3, and a speed limit of 50 km/h. The vehicles enter at the times given by the arrivals of each test. Only the headway of the drivers was adjusted, so that a full queue leaves at the capacities of Section 2.1. The controller is called once per second: it reads the queues and counts from the running simulation and returns the approach that gets green.

PAIR pt proof_sumo_time pm proof_sumo_scatter :: Queue in the circuit and in SUMO, with the same arrivals and greens (SITRA-MPC, T6). || Mean queue of 44 runs in tests T1 to T8. On the dashed line both models agree.

For a direct comparison, both models received the same arrivals and the same greens. The queues rise and fall together ({F:pt}). Over 44 runs the median correlation is 0.92, the lowest 0.59, and most points in {F:pm} lie close to the line. For SITRA-MPC, however, the circuit gives a mean of 18.0 vehicles and SUMO only 13.1. A likely reason is that this controller gives many greens of a few seconds, in which a real vehicle can still slip through while the circuit passes only a fraction of one. All controllers are therefore tested again in SUMO in Section 4.3.

# 3. Proposed Approach

## 3.1 The fourteen test cases

The verified model needs test conditions that are the same for every controller. {T:cases} lists the fourteen cases, which go from normal days to broken equipment, and {F:atlas} shows their demand.

| Group | Case | What happens |
|---|---|---|
| Steady demand | T1 to T4 | 540, 900, 1260 and 1800 vehicles/h |
| Congestion | T5 | Demand steps 540, 1260, 900 vehicles/h |
| | T6, T7 | Surge on B1 from 360 to 1080 vehicles/h, 200 to 400 s (T6 fixed, T7 random arrivals) |
| | T8 | Start with 50 vehicles in the queue |
| Disturbance or fault | T9, T10 | B1 capacity halved, 200 to 400 s; exit capacity reduced by 80%, 200 to 350 s |
| | T11 | Eight extra vehicles on B2 every 60 s, 200 to 500 s |
| | T12, T13 | B1 camera frozen, 200 to 500 s; noise on all cameras, whole run |
| | T14 | B3 lamp off, 300 to 360 s |

TAB cases :: The fourteen cases.

Except in T6, the arrivals are random (Poisson), and B1, B2 and B3 share the demand roughly as 10:7:5. T3 uses 78% of the exit capacity and T4 111%, so in T4 the queues must grow with any controller. T12 and T13 disturb only the sensors: {F:cam} compares what the camera reports with the true queue.

FIG atlas Z034 4.35 :: Demand of the fourteen tests. The shaded areas mark the events. 0.1 vehicles/s = 360 vehicles/h; the values are average rates, not counts of vehicles.

FIG cam Z035 3.4 :: Camera reading and true queue on B1 in T12 and T13.

## 3.2 First controller: SITRA-MPC

SITRA-MPC follows the idea of MPC: at every second it plans the greens of a whole cycle from the present queues and the expected demand. It is a fast rule inside the limits of a predictive design; no cost function is minimised over a horizon. The cycle has 63 s. After three yellows, 54 s of green are left, and {E:mpcc} divides them so that no road is left out and none dominates:

EQ mpcc :: G_1+G_2+G_3=54\ \mathrm{s},\qquad 12\le G_i\le 30\ \mathrm{s}

Each approach first receives 12 s. The remaining 18 s are given out second by second to the approach with the highest score:

EQ mpcs :: \sigma_i=v_i+10\,a_i+b_i,\qquad \sigma_i\leftarrow 0.985\,\sigma_i\text{ after each second received}

In {E:mpcs}, $v_i$ is the camera queue, $a_i$ the nominal demand in vehicles per second, which ICTM-Tetris is not given, and $b_i$ = 0.25 a small bonus for the side roads B2 and B3. The factor 0.985 spreads the seconds over the approaches. The phase order is always B1, B2, B3.

PAIR gp Z011 gs Z012 :: Green times planned by SITRA-MPC in the surge test T6. || Active branch and the three gate signals in the same run.

{F:gp} shows {E:mpcs} at work. During the surge B1 receives its maximum of 30 s, while B2 and B3 fall to the minimum of 12 s. {F:gs} shows the resulting gates. Because the plan changes every second, some greens last only a few seconds.

{F:riv} compares SITRA-MPC with three standard controllers in all fourteen tests. The actuated signal, which only extends or ends a green by detector, is faster in thirteen of them. SITRA-MPC is better only in T13, where noise makes the actuated signal wait for vehicles that are not there.

FIG riv Z021 4.9 :: Mean delay (s per vehicle) of SITRA-MPC and three standard controllers, five tuning seeds. Bold: best of the four.

## 3.3 New controller: ICTM-Tetris

{F:riv} raises the question why a simple actuated signal beats a planned cycle. Two reasons were found. SITRA-MPC divides a fixed cycle, so an empty road still gets its 12 s, and it believes every camera reading. ICTM-Tetris keeps the junction, the interlock, the yellow and the tests and replaces only the decision. It has no cycle. Every second it asks which approach fits best at this moment. The name comes from the game: vehicles are weighted blocks, a green places a piece, and the exit road is the space that must not fill up.

**Inputs and outputs.** Each second the controller receives the camera queues $z_i$ of B1 to B4 and the detector counts $n_i$ of B1 to B3. It is not told the demand or the capacities. Its only output is the approach that has green, or none during yellow. {F:algo} shows the complete execution order, and the listing below gives the same steps with their equations.

ALG Algorithm 1. ICTM-Tetris, executed once per second
1. Read $z_i$ and $n_i$. Predict every queue with {E:pred}.
2. If a camera shows the same value for 8 s while traffic moves, keep the prediction; otherwise correct it with {E:corr} and {E:gain}.
3. Learn the arrival and discharge rates with {E:learn}. Update the exit fill $f$ and the alarm $p$.
4. Score all approaches with {E:score}.
5. If yellow is running, start the chosen green after 3 s; else if the minimum green is not over, keep the green.
6. Else if $f$ passes 45%, rotate the greens until it falls below 35%.
7. Else end the green if another road has waited over 120 s, if the road is empty, blocked or without flow for 3 s, or if 50 s are reached and {E:clr} allows no extension.
8. If the green ends, choose the road with the longest wait over 120 s, otherwise the highest score. If it is a new road, start the yellow.
END

FIG algo flow_algorithm 4.55 :: Execution of ICTM-Tetris in every second. Orange: learning and choosing. Yellow: decisions. Two details are not drawn: a green is held while a platoon is arriving, and a police mode for city networks.

**Estimating the queue.** The estimator predicts by counting and corrects by camera, as in a Kalman filter [@kalman1960]. Here $x_i$ is the estimate of the last second and $\hat s_i$ the learned discharge rate:

EQ pred :: x_i^-=\mathrm{max}\left(0,\ x_i+n_i-g_i\,\hat s_i\,\Delta t\right)

EQ corr :: x_i=\mathrm{max}\left(0,\ x_i^-+K\,(z_i-x_i^-)\right)

{E:pred} is {E:kcl} in discrete form, so the controller carries its own small copy of the circuit. The gain $K$ in {E:corr} decides how far the camera is trusted. It starts from 0.6 (0.25 if the reading is off by three vehicles or more) and is limited by {E:gain}. There, $\hat R$ is the camera noise learned from past errors [@mehra1970] and $Q$ = 0.1 the uncertainty of the count. A clean camera therefore counts much more than a noisy one.

EQ gain :: K\le\frac{\sqrt{Q^2+4Q\hat R}-Q}{2\hat R},\qquad 0.15\le K\le 0.6

**Learning the rates.** The arrival rate $\hat a_i$ is smoothed with its trend $r_i$ by Holt's method [@holt2004], and the discharge rate follows the measured outflow $m_i$ during green:

EQ learn :: \hat a_i\leftarrow 0.05\,n_i+0.95\,(\hat a_i+r_i),\qquad \hat s_i\leftarrow \hat s_i+0.05\,(m_i-\hat s_i)

{E:learn} lets the controller notice an incident without being told, because $\hat s_i$ falls when a lane is blocked.

**Choosing the phase.** The score of {E:score} multiplies five questions: how long is the queue, how fast does it leave, how long has it waited, is the exit in alarm, and is there room on the exit?

EQ score :: S_i=\hat s_i\,V_i\,(1+0.02\,w_i)\,(1-p)\,(1-f^2)\,\mu(f),\qquad V_i=0.4\,x_i

Queue times discharge rate is the known c-mu priority rule [@vanmieghem1995]. The weight of a car is 0.4, $w_i$ is the time since the last green, and $f=x_4/20$ is the fill of the exit road, which is assumed to hold 20 vehicles. The alarm $p$ switches on at $f$ = 80% and off at 60%. The factor $\mu(f)$ falls from 1 at $f$ = 30% to 0.05 at about 45% and so holds traffic back early. After a detected disturbance, $V_i$ is reduced by a quarter of the exit queue as back-pressure (BP).

**Extending a green.** After 50 s, a green may continue up to 75 s if the queue will be cleared in the time that is left and nobody else has waited over 90 s. The clearing time, with a denominator of at least 0.05 vehicles/s, is

EQ clr :: T_c=\frac{x_i}{\hat s_i-\hat a_i}

{E:clr} saves the 3 s of yellow that would be needed to come back to a nearly empty road. {T:set} gives the settings, and {T:map} connects every equation with its step, its decision and its visible result.

| Setting | Value | Setting | Value |
|---|---|---|---|
| Minimum green | 10 s, shrinks to 7 s if wasted | Exit alarm | on at 80%, off at 60% |
| Maximum green | 50 s, up to 75 s by extension | Frozen camera | same value for 8 s |
| Yellow | 3 s | Road counted as empty | below 0.25 vehicles |
| Longest wait before being next | 120 s | Weight of a car | 0.4 |

TAB set :: Settings of the final ICTM-Tetris.

| Equation | Algorithm step | Controller decision | Simulation output |
|---|---|---|---|
| {E:kcl}, {E:exit} | Traffic model, every second | None (response) | Capacitor voltages, {F:pv} |
| {E:excl}, {E:gate} | Interlock and gate drive | At most one green | Gates and lamp currents, {F:bus} |
| {E:delay}, {E:energy} | Evaluation after the run | None (measure) | Mean delay, {F:sum}; energy, {F:ct} |
| {E:buck}, {E:duty} | Layer B only | None (24 V supply) | DC link and bus voltage, {F:bus} |
| {E:mpcc}, {E:mpcs} | SITRA-MPC plan | Length of the three greens | Planned greens, {F:gp} |
| {E:pred}, {E:corr} | Steps 1 and 2 | Which queue to believe | Delay in T12, {F:d12} |
| {E:gain} | Step 2 | Trust in the camera | Delay in T13, {F:d13} |
| {E:learn} | Step 3 | Adapts to a slower road | Queues in T9, {F:q9} |
| {E:score} | Steps 4 and 8 | Next approach | Greens, e.g. {F:q6} |
| {E:clr} | Step 7 | Extend or end a green | Long greens in T4, {F:q4} |

TAB map :: From equation to algorithm, decision and output.

{F:same} shows the two controllers side by side in the same surge. SITRA-MPC repeats its cycle and lets the queue rise to 14.8 vehicles. ICTM-Tetris gives short greens at first, lengthens those of B1 during the surge and stays at 10.1.

FIG same Z037 4.0 :: The same surge (T6) under SITRA-MPC and under ICTM-Tetris.

## 3.4 The fourteen versions of ICTM-Tetris

The algorithm of {F:algo} was reached in fourteen versions. {T:ver} gives the main change of each one, and {F:vbed} shows how each was judged when it was written.

| Version | Main change |
|---|---|
| v1, v2 | Vehicles become weighted blocks; eleven repairs, among them blocks that release step by step |
| v3 | Decides by how fast an approach empties |
| v4, v5, v6 | Kalman prediction; queue of a junction without camera; real camera range of 60 m |
| v7, v8 | City rules (nobody waits over 120 s, police officers on call); back-pressure from the exit road |
| v9, v10 | Green time from queue statistics; minimum green that adjusts itself |
| v11, v12 | All parts together; statistical green removed, discharge rate learned |
| v13 | Rules of v3 combined with the best city parts |
| v14 | Learns arrivals and camera noise, extends a green that will clear |
| Final | Longest green 50 s, lower limit for an empty road |

TAB ver :: The versions of ICTM-Tetris.

The beds in {F:vbed} differ, so the versions were also rebuilt for this junction and run on the same fourteen tests ({F:vheat}). Version 1 beats SITRA-MPC in twelve tests but fails in T8, because it releases a queue only if all of it fits on the exit road. Version 3 brings the largest step. Versions 4 to 6 add parts that need neighbouring junctions and gain nothing here, and versions 7 to 11 are slower than version 3. The progress was thus not steady.

FIG vbed Z078 4.2 :: Every version on the test bed where it was judged. Red: a version that failed or lost there. Beds (a) to (d) are the project's own network models, so they cannot be compared with (e) and (f).

FIG vheat heat_versions 6.3 :: All versions in all tests: mean delay in seconds, unseen seeds. Colour: delay divided by the best version in that test. Bold: best version.

{F:vlast} shows the last steps. From the version 3 core to the final version the mean falls from 28.0 to 26.2 s. Switching off single parts of the final controller ({F:abl}) tells which of them matter at one junction: the self-adjusting minimum green is worth 1.2 s, the discharge rate and the learned camera noise about 0.2 s each, and the other parts almost nothing. Those were written for networks or rare faults.

PAIR vlast Z075 abl Z077 :: Mean delay of the last versions. The axis starts at 24 s. || Extra delay when one part of the final version is switched off.

# 4. Results and Discussions

## 4.1 Set-up and results in the fourteen tests

Eight controllers are compared: ICTM-Tetris, SITRA-MPC, Webster [@webster1958], the actuated signal [@fhwa2008timing], max-pressure [@varaiya2013maxpressure], SOTL [@gershenson2005sotl], cyclic max-pressure [@anderson2018cycle] and capacity-aware back-pressure [@gregoire2015capacity]. All use the same arrivals, the same 3 s of yellow and the same camera faults. Five random seeds were used for tuning and ten unseen seeds for checking. Delays in the text are for unseen seeds.

Each test has two figures. The first shows (a) the total queue of all eight controllers as the mean of the tuning seeds, (b) the queue on each road under ICTM-Tetris in one run and (c) its greens. The second shows the mean delay of the eight controllers and of the Tetris versions. The shaded area marks the event.

RES 1 :: T1. Low demand :: With little traffic, most delay comes from giving green to empty roads. ICTM-Tetris clears each small queue and moves on, and it leaves the green on B1 when nobody else is waiting ({F:q1}). Its queue is the lowest for most of the run. The delay is 9.1 s; SOTL follows with 11.1 s and SITRA-MPC needs 16.6 s ({F:d1}).

RES 2 :: T2. Moderate demand :: The behaviour is that of T1 with longer queues. In {F:q2} the queue of ICTM-Tetris stays near five vehicles, while that of SITRA-MPC passes ten. The delay is 14.4 s against 16.3 s for SOTL and 26.5 s for SITRA-MPC ({F:d2}).

RES 3 :: T3. High demand :: Near the capacity limit, the time lost in yellow matters more. ICTM-Tetris gives longer greens than in T2 ({F:q3}). Five controllers let the queue grow beyond 30 vehicles, while ICTM-Tetris, SOTL and Actuated stay below 26. The lead over SOTL is only 1.3 s ({F:d3}).

RES 4 :: T4. Oversaturated demand :: More vehicles arrive than can leave. ICTM-Tetris answers with long greens, some of them extended by {E:clr} ({F:q4}). This slows the growth but does not stop it: the queue rises until the end for all eight controllers, and 103 s per vehicle is still a jam ({F:d4}).

RES 5 :: T5. Step demand :: The demand rises at 300 s and falls at 600 s. ICTM-Tetris peaks at about 16 vehicles and SITRA-MPC at about 25 ({F:q5}). After the step down, ICTM-Tetris, SOTL and Actuated return to normal much sooner than the rest. The delay is 18.8 s against 20.3 s for SOTL ({F:d5}).

RES 6 :: T6. Surge on B1, fixed arrivals :: Without random arrivals, each tooth in {F:q6} is one red and one green. During the surge the teeth of B1 grow but stay regular. Capacity-aware BP holds traffic back too long and reaches 31 vehicles, while ICTM-Tetris peaks at 10. The delay is 14.8 s against 16.3 s for SOTL ({F:d6}). Versions 13 and 14 were 0.4 s better here than the final one.

RES 7 :: T7. Surge on B1, random arrivals :: This test checks that T6 was not a lucky pattern. In {F:q7} ICTM-Tetris stays below nine vehicles, and SITRA-MPC reaches 18. The lead over SOTL is 2.2 s, slightly larger than in T6 ({F:d7}).

RES 8 :: T8. Congested start :: All controllers begin with 50 vehicles. ICTM-Tetris empties B1 first, because it flows fastest, and then serves B2 and B3 with long greens ({F:q8}). SOTL is ahead between 300 and 400 s and gets back to normal first. ICTM-Tetris still has the lowest delay, by 1.2 s ({F:d8}).

RES 9 :: T9. Incident on B1 :: B1 loses half of its capacity for 200 s. ICTM-Tetris measures the slower discharge ({E:learn}) and adapts, so its queue hardly changes ({F:q9}). SITRA-MPC carries a longer queue even after the incident. The delay is 16.7 s, about 2 s more than in T2, against 30.8 s for SITRA-MPC ({F:d9}).

RES 10 :: T10. Exit blocked :: With the exit nearly closed, the queue on B4 rises to its limit of 15 vehicles ({F:q10}). ICTM-Tetris has the lowest delay ({F:d10}), but SOTL recovers faster. In one of the ten unseen runs the police mode of ICTM-Tetris took over, which the other controllers do not have.

RES 11 :: T11. Platoons on B2 :: Every 60 s eight vehicles arrive together, which gives the steps in {F:q11}. ICTM-Tetris answers with long greens on B2 and has cleared most of a group before the next one comes. SOTL is close behind; the gap is only 1.0 s ({F:d11}).

RES 12 :: T12. Frozen camera on B1 :: The camera shows the same old number for 300 s. ICTM-Tetris notices this, continues with its prediction ({E:pred}) and keeps switching as before ({F:q12}). SOTL trusts the camera, and its queue climbs to 35 vehicles. It falls from second place in most tests to last place here ({F:d12}).

RES 13 :: T13. Camera noise :: Noise can make a controller switch too often or wait for nothing. ICTM-Tetris learns the noise and lowers its trust in the camera ({F:q13}). The delays are 17.0 s for ICTM-Tetris, 20.8 s for SOTL and 21.1 s for SITRA-MPC. Actuated falls back to 28.0 s ({F:d13}).

RES 14 :: T14. Lamp off on B3 :: For 60 s a green on B3 has no effect. ICTM-Tetris sees that nothing moves, serves the other roads and clears B3 later with one long green ({F:q14}). Its queue rises the least of all eight, and the delay is 16.5 s against 20.3 s for SOTL ({F:d14}).

## 4.2 Summary and electrical view

{F:sum} brings all delays together. ICTM-Tetris is the best in every row, with a mean of 26.2 s. The best rival, Actuated, needs 30.9 s, which is 18% more, and SITRA-MPC 42.2 s. Each rival has at least one test in which it is clearly weak, such as Actuated in T13 and SOTL in T12. On the tuning seeds ICTM-Tetris has 26.8 s, so the order holds on both sets of seeds.

FIG sum Z109 5.4 :: Mean delay (s per vehicle) of eight controllers in all fourteen tests, unseen seeds. Bold: best.

A low mean delay does not always mean the fastest recovery. {F:rec} gives the time until the queue is back to normal after the event. ICTM-Tetris is the fastest only in T14; in T8 and T10 SOTL is faster.

FIG rec Z111 5.0 :: Recovery time (s) after the event, mean of the runs that recovered.

The same results can be read on the electrical side. {F:ct} shows ICTM-Tetris in the Simscape circuit: every green is a current pulse at the capacity of that road, and the voltage falls while it flows. {F:eff} compares the electrical effort of all controllers in this test. Compared with SITRA-MPC, ICTM-Tetris lowers the peak voltage from 14.8 to 10.1 V and the peak stored energy from 77 to 27 J. It pays for this with the most gate switching, 96 events against 91. The conduction loss is practically the same, because every controller has to move the same vehicles.

PAIR ct Z116 eff Z117 :: ICTM-Tetris in the Simscape circuit, test T6: voltages, currents and stored energy. || Electrical effort of eight controllers in T6, calculated from the queue model.

## 4.3 SITRA Junction in SUMO

The comparison was repeated with single vehicles, with all eight controllers deciding live in SUMO on the ten unseen seeds. T9 and T10 are left out, because this SUMO model cannot change a road capacity during the run.

FIG hlive heat_live 6.3 :: SITRA Junction in SUMO: mean delay in seconds in twelve tests. Colour: delay divided by the best controller in that test. Bold: best.

ICTM-Tetris again has the lowest mean delay in all twelve tests ({F:hlive}), but the lead is smaller, and in T1, T3 and T6 it is below one second. Counting single runs, it is the best in 87 of 120. Its mean hardly changes between the models, 28.4 s in SUMO and 27.6 s in the circuit for the same tests. SITRA-MPC is now second with 33.1 s, ahead of Actuated with 36.0 s. The circuit was therefore too hard on SITRA-MPC, as Section 2.7 suggested: the gain of ICTM-Tetris over it is 14% in SUMO and not 37% as in the circuit.

## 4.4 Coimbatore in SUMO: 333 signals

{F:smap} shows the road network of Coimbatore from OpenStreetMap, now with traffic in both directions. It has 333 signals, of which only 23 are marked in OpenStreetMap; the other 310 are assumed where main roads meet. Version 13 is used here, because it has the rules for networks.

FIG smap Z065 4.0 :: Road network of Coimbatore in SUMO with the test corridor on Avinashi Road.

In the full city ({F:ncity}) the mean time loss is 283 s, 32% less than with Actuated. The demand is heavy, and with any controller only about half of the trips finish within the 90 minutes.

FIG ncity Z073 4.6 :: Full city, 333 signals: time loss (s per vehicle) in seven events.

On the corridor ({F:ncor}) the loss is 423 s, 13% less than with max-pressure. Part of this comes from police officers whom ICTM-Tetris may call to a dark signal. Without them the lead is 7%, which is the fairer number. In the festival surge max-pressure is slightly better, 647 against 664 s. The two systems named in {F:ncor} are described in [@hunt1981scoot; @sims1980scats].

FIG ncor Z071 5.3 :: Avinashi Road corridor in SUMO: time loss (s per vehicle) in seven events. SCOOT-like and SCATS-like are simplified versions of the split, cycle and offset optimisation technique and the Sydney coordinated adaptive traffic system; CCTV is closed-circuit television, VIP a very important person.

## 4.5 Public benchmark networks

The city rules were developed on the Coimbatore network, so it is not a neutral test. The last step uses the eight public networks of RESCO, the reinforcement learning benchmarks for traffic signal control [@ault2021resco], without any new tuning. The results in {F:resco} are mixed: ICTM-Tetris is the best on four networks, level with max-pressure on one and behind on three. The largest loss is on the Ingolstadt corridor, where it is 63% behind Actuated.

FIG resco Z074 4.9 :: RESCO benchmark: mean delay (s) on eight public networks, five runs. Bold: best.

## 4.6 Discussion

The results support four statements of different strength. (1) *Electrical model:* the Simscape circuit solves the traffic equations almost exactly, and SPICE confirms it. (2) *Traffic model:* the circuit follows SUMO well for greens of normal length, but it is too strict with very short ones. (3) *Algorithm:* the order of the controllers changes between the circuit and SUMO, but ICTM-Tetris is first in both. Its advantage comes mainly from not wasting green, as the switched-off parts in {F:abl} show, and in the fault tests from checking its sensors. (4) *Integration:* recorded decisions drive the traffic circuit, and the power path follows a gate sequence with the interlock in place. A closed loop from the live controller to the lamp current remains to be shown.

## 4.7 Limitations

1. Demand, capacities and most city signals are assumed. No field counts were available.
2. The junction model is one-way, with one lane group per approach, no pedestrians and no start-up loss.
3. The component values of the power path are placeholders and no hardware was built. The SPICE netlists were not run in LTspice.
4. The settings were tuned on the same fourteen kinds of test. The unseen seeds change the arrivals, not the tests.
5. The final version was tested in SUMO only at SITRA Junction; the city and RESCO results are for version 13.

# 5. Conclusions

This paper presented a framework that joins traffic control with a power-electronics twin of SITRA Junction. The queues become capacitor voltages, and these match the traffic model within 8.7 µV in 64 Simscape runs. On this basis SITRA-MPC, a cyclic controller, was found to be slower than an actuated signal in thirteen of fourteen tests of the circuit. ICTM-Tetris removes the cycle, estimates the queues and learns how far each camera can be trusted.

ICTM-Tetris gives the lowest mean delay of eight controllers in all fourteen tests of the circuit, 15% below the best rival, and in all twelve tests in SUMO, 14% below the best rival. In Coimbatore, version 13 leads by 7 to 13% on the corridor and by 32% in the full city. On public networks it wins four of eight, so it is not the best everywhere. Its strength at the junction is that it keeps working when a camera freezes, a lamp fails or an exit is blocked.

Three steps follow. Traffic counts at SITRA Junction should replace the assumed demand and capacities, and the opposite direction should be added. The live controller should drive the power path through a complete test, with components selected from datasheets. A hardware prototype and a trial on the road would then show whether the gains hold outside simulation.

# References

::: {#refs}
:::
