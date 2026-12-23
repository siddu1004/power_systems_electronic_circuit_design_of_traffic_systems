# Abstract

This paper tells the whole story of one project, in the order in which it happened. We began with one real junction, SITRA Junction on Avinashi Road in Coimbatore, and one idea: a traffic queue behaves like the charge on a capacitor, and a green signal behaves like a closed switch. From that idea we built a first controller (SITRA MPC), a set of rival controllers, a physical circuit in Simscape, and a bench of fourteen tests, T1 to T14. The first controller lost to a common vehicle-actuated signal in thirteen of the fourteen tests. That loss led to a second controller, Tetris, in which vehicles are weighted blocks and each green is chosen like the placement of a piece. Its first version gridlocked. We found eleven holes, repaired them, and continued through fourteen versions, several of which made things worse and were rejected. The final controller, ICTM-Tetris, has the lowest mean delay of eight controllers in all fourteen tests: 26.8 s per vehicle against 32.0 s for the best rival on the tuning seeds, and 26.2 s against 30.9 s on unseen seeds. In SUMO microsimulation of Coimbatore it reduces time loss by 13 to 16 % on the Avinashi Road corridor and by 32 % on the full city against the best rival that does not gridlock. The same control signals drive a Simscape circuit whose capacitor voltages follow the queues within 8.7 µV. We also report where it does not win: it is not the fastest to recover in several tests, it switches more often than the others, and on three of eight public benchmark networks another controller is better. All results are from simulation; demand and lane capacities are assumed, not measured.

**Keywords:** traffic signal control, switched-capacitor model, model predictive control, max-pressure, Kalman filter, SUMO, Simscape, Coimbatore

# How to read this paper

Most stages have the same four parts: *what we wanted*, *what we did*, *what happened* and *what we learned*. The figures follow the timeline, and each file name in the project folder says exactly what the figure shows. {F:time} gives the whole journey on one page.

Four words are used throughout.

| Word | Meaning |
|---|---|
| Delay | Mean waiting time per vehicle, in seconds. Lower is better. |
| Recovery time | Time after an event until the queue is back at the level of the same controller's own event-free run. |
| Excess queue | Extra vehicle-seconds of queue caused by the event. |
| Tuning / unseen seeds | Random arrival patterns used to choose settings (101–105) and patterns never used for choosing (201–210). |

: Words used throughout the paper.

FIG time stage_00 timeline_of :: The whole journey on one page. Blue: idea and first controller. Green: circuit and tests. Yellow: Tetris versions that were kept. Red: steps that failed or corrected us. Dates come from the project repository; versions 1 to 7 were stored together, so only the latest possible date is known for them.

# Stage 1. The place: SITRA Junction

**What we wanted.** A real junction, simple enough to model completely and busy enough to matter.

**What we did.** We chose SITRA Junction, where the Kalapatti side road and the airport road meet Avinashi Road. {F:map} shows its position, redrawn from OpenStreetMap [@haklay2008osm], and {F:close} shows the street level, where a flyover carries through traffic above the surface signal. We model the surface signal only.

FIG map stage_01 map_of_sitra_junction :: SITRA Junction on Avinashi Road, Coimbatore, with the four modelled branches: B1 from Hope College, B2 from Kalapatti, B3 from the airport and B4, the exit towards Goldwins.

FIG close stage_01 close_up :: Street-level map of SITRA Junction. Dashed: bridge decks of the flyover. Red: position of the surface signal studied in this paper.

The model in {F:tmodel} has three approaches that share one signal and one exit. Only one approach can be green at a time, and every change costs 3 s of yellow. The saturation flows (0.65, 0.35, 0.25 and 0.45 veh/s) are assumed values, not field counts.

FIG tmodel stage_01 traffic_model :: The traffic model of SITRA Junction: three approaches, one signal and one shared exit, with the assumed saturation flows.

Much later, one junction was no longer enough. {F:corr} shows the Peelamedu–Avinashi Road corridor and {F:city} the full city network used in Stages 9 and 10.

FIG corr stage_01 map_of_peelamedu :: The Peelamedu–Avinashi Road corridor used for the network tests: 36 junctions, of which 32 are signalised.

FIG city stage_01 map_of_the_full :: The full Coimbatore network used for the city tests: 521 junctions, of which 348 are signalised (20 are tagged as signals in OpenStreetMap; the others are inferred).

**What we learned.** Drawing the map again corrected an old mistake: the site map in our earlier reports had its pin about 900 m away from the junction. The maps here replace it.

# Stage 2. The idea: traffic as a circuit

**What we wanted.** As electrical engineers, we wanted to use the tools we know, such as charge, current, switches and protection, on a traffic problem. Circuit analogies for transport networks exist [@tolmachev2019circuits; @moyalan2025evacuation]; our aim was to control a signal with one and then build the circuit.

**What we did.** We wrote a dictionary ({F:dict}). One vehicle is one coulomb. A queue of $q$ vehicles is a capacitor of 1 F charged to $q$ volts. Arrivals are a current source, green is a closed MOSFET, and yellow is dead time.

FIG dict stage_02 dictionary :: The dictionary that translates every traffic quantity into a circuit quantity. Every later stage uses this table.

With it, the queue of approach $i$ follows Kirchhoff's current law, {E:kcl}, and the exit road collects what the approaches release, {E:exit}:

EQ kcl :: C\,\frac{dv_i}{dt}=a_i-g_i\,d_i,\qquad d_i=\min\!\left(s_i,\frac{q_i}{\Delta t}\right),\qquad v_i=q_i,\; C=1\text{ F}

EQ exit :: C\,\frac{dv_4}{dt}=\sum_{i=1}^{3} g_i\,d_i-d_4

Here $a_i$ is the arrival rate, $g_i\in\{0,1\}$ the green, $s_i$ the saturation flow and $d_i$ the departure rate. Two conflicting greens would be a shoot-through, so {E:excl} must always hold:

EQ excl :: g_1+g_2+g_3\le 1

**What we learned.** Every controller in this paper only decides $g_i$. That made it possible to test all of them on the same circuit later.

# Stage 3. SITRA MPC, our first controller

**What we wanted.** A controller that looks ahead and shares the green according to need.

**What we did.** SITRA MPC works in a 63 s cycle: three greens and three yellows of 3 s, so 54 s of green are shared out under {E:mpcc}:

EQ mpcc :: G_1+G_2+G_3=54\ \mathrm{s},\qquad 12\le G_i\le 30\ \mathrm{s}

Each approach first receives 12 s. The remaining 18 s are given out one second at a time to the approach with the highest score in {E:mpcs}, where $\hat d_i$ is the expected arrival rate and $b=(0,\,0.25,\,0.25)$ protects the two side roads:

EQ mpcs :: \sigma_i=q_i+10\,\hat d_i+b_i,\qquad \sigma_i\leftarrow 0.985\,\sigma_i\text{  after every second received}

This is an honest description of the code: a fast greedy allocation inside the limits of a predictive design, not an online numerical optimiser.

**The first test.** {F:dem} shows it. B1 triples its demand from 0.10 to 0.30 veh/s between 200 and 400 s.

FIG dem stage_03 demand_profile :: The first test: arrivals on the three approaches. B1 surges from 0.10 to 0.30 veh/s between 200 and 400 s (shaded). This later became test T6.

**What happened.** The B1 queue rises to 12.3 vehicles and falls again ({F:sq}). The total queue averages 4.78 vehicles before the surge, 11.97 during it and 7.34 after it, with a peak of 15.2 ({F:stot}). The junction survives, but it does not return to its old level by the end of the run.

FIG sq stage_03 queue_of_every :: Queue of every branch under SITRA MPC during the surge. The exit B4 fills in bursts because it receives whatever the green approach releases.

FIG stot stage_03 total_queue :: Total queue before, during and after the surge under SITRA MPC. Dashed: mean of each period.

{F:sgreen} explains the behaviour. During the surge B1 is already at its 30 s limit, so the controller has nothing left to give. The plan is recalculated every second, so the borders between greens move, and some greens in {F:sgate} are cut to one or two seconds, shorter than the planned minimum. This is a weakness of our first controller that we saw only later.

FIG sgreen stage_03 green_time :: Green time planned for each approach by SITRA MPC, recalculated every second. B1 stays at its 30 s limit through most of the surge.

FIG sgate stage_03 which_branch :: (a) Branch that has green and (b) the three switch commands. Only one switch is on at any time.

**Checking the model.** The same controller was run on the fluid model and on the switched model. The two queues are identical ({F:sflu}), and the charge balance of every branch closes to about $10^{-15}$ vehicles, which is computer rounding ({F:skcl}). {F:sorig} keeps the fourteen plots of that time exactly as MATLAB drew them.

FIG sflu stage_03 fluid_model :: Fluid model against switched model: total queue, B1 queue and their difference, which is exactly zero.

FIG skcl stage_03 vehicle_conservation :: Kirchhoff residual of every branch. No vehicle is created or lost.

FIG sorig stage_03 the_original :: The original fourteen MATLAB plots, exactly as they were first produced. They are kept here as a record; their content is redrawn in readable form in the figures above.

**What we learned.** The model was right, but one controller alone proves nothing. We needed rivals.

# Stage 4. The first rivals: Webster, Actuated and Max-Pressure

**What we wanted.** To know whether SITRA MPC is good, not only whether it works.

**What we did.** We added three well-known controllers: Webster's fixed-time plan [@webster1958], vehicle-actuated control with gap-out and max-out [@fhwa2008timing], and Max-Pressure [@tassiulas1992; @varaiya2013maxpressure], which serves the approach with the largest pressure in {E:mp}:

EQ mp :: w_i=s_i\,(q_i-q_4)

**What happened.** In steady demand ({F:r1}) all four look alike when traffic is light. At high demand Actuated separates from the rest. {F:r2} shows the same as a curve: at 0.35 veh/s Actuated has 41 s of delay while the other three are above 60 s.

FIG r1 stage_04 queue_over :: Queue over time in the steady tests T1 to T4 for the first four controllers (mean of five seeds). At 0.50 veh/s the demand is above capacity, so every queue grows.

FIG r2 stage_04 delay_throughput :: Delay, vehicles served and largest queue against demand for the first four controllers.

In the step test T5 and the surge test T6 ({F:r3}), Webster's fixed plan suffers most because it cannot react. {F:r4} gives the recovery after congestion and {F:r5} after injected faults. Two honest readings: SITRA MPC recovers faster than Actuated in T5, and Webster is untouched by the camera faults T12 and T13 because it does not use a camera at all.

FIG r3 stage_04 queue_response :: Response to a demand step (T5) and to the B1 surge (T6) for the first four controllers.

FIG r4 stage_04 recovery_time_and_excess_queue_after_congestion :: Recovery time and excess queue after congestion, T5 to T8. "never": the queue did not return to the event-free level in any run.

FIG r5 stage_04 recovery_time_and_excess_queue_after_injected :: Recovery time and excess queue after injected faults, T9 to T14.

{F:r6} is the figure that changed the project. SITRA MPC is best in one test of fourteen, the noisy camera T13. Actuated is best in the other thirteen.

FIG r6 stage_04 mean_delay :: Mean delay of the first four controllers in all fourteen tests (five seeds). Bold: best in the row. Actuated beats our first controller in thirteen tests.

**What we learned.** Our own controller had lost, and we knew why. It is tied to a 63 s cycle and must give every approach at least 12 s, even an empty one. Actuated simply leaves when a road is empty. But T13 also showed Actuated's weakness: noise makes it hold green for vehicles that do not exist. A better controller had to leave early *and* know when not to trust its camera.

# Stage 5. From equations to a real circuit

**What we wanted.** To show that the circuit is more than a picture: the same queues should appear as voltages in a physical circuit simulator.

**What we did.** The model was built in three steps. First, a switched-capacitor circuit in Simulink ({F:c1}). Its voltages equal the queues of the fluid model.

FIG c1 stage_05 switched_circuit :: The switched circuit driven by the ICTM-Tetris gate commands in the surge test: capacitor voltage and queue, net capacitor current, and the voltage error, which is exactly zero.

**A fault we found and corrected while writing this paper.** The first SITRA MPC run of the integrated Simulink model was wrong. Its controller block was only a placeholder with a constant output, so B1 stayed green for all 601 samples, B2 and B3 were never served, and their queues grew to 42 and 30 vehicles ({F:cfault}). The automatic check had reported PASS, because it tested the charge balance but not the service of every approach, and the balance is correct even when the gates are not. We connected the recorded SITRA MPC signals, as for the other four controllers, added two checks (the gates must equal the recorded gates, and every approach must get green), and repeated the run. The mean queue is now 8.03 vehicles instead of 36.33, the peak is 15.21 vehicles, the voltage error is zero, and all five controllers pass. The queues equal those of the traffic model to within 4 × 10⁻¹⁴ vehicles. The model replays the recorded decisions of each controller; it does not solve the MPC problem inside Simulink. The delay results of SITRA MPC in this paper come from a different program and were never affected.

FIG cfault stage_05 the_fault :: The fault in the integrated Simulink model of SITRA MPC and its correction. (a) The first run never serves B2 and B3. (b) The repeated run with the recorded signals. The two vertical scales differ.

Second, a hardware interlock. Every change of gate leaves 5 µs with all gates off ({F:cdead}), the electrical version of all-red. No overlap was found in any run.

FIG cdead stage_05 five_microsecond :: Dead time between conflicting gates. (a) Requested and actual gates. (b) Zoom on one change: 5 µs with every gate off.

Third, the physical model in Simscape. {F:ctop} shows its two layers. Layer A is the traffic circuit ({F:cschA}). Layer B is the power path of the signal cabinet, from 230 V mains through a transformer, a rectifier and a buck converter [@erickson2020] to the 24 V signal heads ({F:cschB}).

FIG ctop stage_05 simscape_model_top :: Top level of the Simscape model: Layer A is the traffic circuit, Layer B the power path.

FIG cschA stage_05 simscape_schematic_of_the_traffic :: Simscape schematic of the traffic circuit: current sources for arrivals and departures, and one capacitor per branch.

FIG cschB stage_05 simscape_schematic_of_the_power :: Simscape schematic of the power path from the 230 V mains to the signal heads.

**What happened.** The physical capacitor voltages follow the model queues of all four branches with an error of about one microvolt ({F:cphy}). {F:cgate} shows the gates, the arrival currents, the delivered charge and the stored energy, which follows {E:en}:

EQ en :: E=\tfrac12\,C\sum_{i} v_i^2

FIG cphy stage_05 simscape_physical :: Physical capacitor voltages in Simscape against the queues of the traffic model under SITRA MPC, and the tracking error in microvolts.

FIG cgate stage_05 mosfet_gates :: MOSFET gates, arrival currents, charge delivered to the exit and energy stored in the capacitors.

All four controllers then drove the same circuit ({F:cfour}). The power path starts up and holds the 24 V bus at 23.99 V on average, between 22.25 and 25.94 V, while the three channels switch ({F:cpow}).

FIG cfour stage_05 first_four :: The first four controllers driving the same physical circuit in the surge test: total capacitor voltage of the three approaches.

FIG cpow stage_05 power_path :: Start-up of the power path. (a) DC link and 24 V bus with the ±10 % band. (b) Current of the three signal channels.

Real parts age and heat up. A worn capacitor (10 mΩ) shifts the reading by at most 6.5 mV, and a simple compensation removes the shift ({F:cs6}); without it, nine false detector triggers appeared, with it none. The MOSFET junction reaches 40.90 °C in a 40 °C cabinet, far below its 150 °C limit ({F:cs7}).

FIG cs6 stage_05 S6 :: Capacitor ageing: B1 sensor voltage before and after compensation, and the voltage lost in the series resistance.

FIG cs7 stage_05 S7 :: MOSFET losses in the B1 channel and junction temperature.

**What we learned.** The circuit is faithful, so a better controller will also be better in hardware. And a test that checks only one property can pass a wrong result; we now also check that every approach is served.

# Stage 6. Building the fourteen tests

**What we wanted.** Fair, repeatable tests that cover normal days, bad days and broken equipment.

**What we did.** {F:atlas} shows all fourteen. T1 to T4 raise the demand. T5 to T8 create congestion. T9 to T14 break something: a lane, the exit, the arrival pattern, a camera, all readings, or a signal lamp. T6 has fixed arrivals; all others use random arrivals with five tuning seeds and ten unseen seeds.

FIG atlas stage_06 atlas :: Atlas of the fourteen tests: arrival rate of each approach and, shaded, the injected event. T11 shows the arrivals averaged over 60 s because its platoons are single bursts.

{F:cam} shows the two sensor faults from the controller's side. In T12 the camera repeats one old number for 300 s. In T13 every reading is wrong by about two vehicles.

FIG cam stage_06 what_the :: What the controller sees. (a) T12: the B1 camera freezes from 200 to 500 s. (b) T13: every reading carries noise with a standard deviation of two vehicles.

**The recovery measure was rewritten.** Our first controller script used a fixed limit of five vehicles, but in most of these tests the normal queue is already near or above that limit. The final version runs every test twice with the same random arrivals, once with and once without the event, and compares the two queues as in {E:exc}. $T_{\mathrm{ev}}$ is the event time.

EQ exc :: X=\int_{T_{\mathrm{ev}}}^{T_{\mathrm{end}}}\max\left(0,\;Q_{\mathrm{event}}(t)-Q_{\mathrm{twin}}(t)\right)\,dt

**What we learned.** With the tests fixed, we could stop arguing about opinions. Every later idea had to win here or be dropped.
