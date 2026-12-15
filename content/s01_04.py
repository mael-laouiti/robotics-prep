"""Seminars 1-4 content."""
from . import equations as eq

SEMINARS_1_4 = [
    {
        "id": "S1",
        "kind": "seminar",
        "title": "Real-time systems, the robot loop, VLAs, EU AI Act",
        "takeaways": [
            "Real-time classes: non-real-time (no deadlines), soft (a missed deadline lowers quality, e.g. a dropped video frame), firm (a late result is useless but harmless), hard (a missed deadline is a system failure, e.g. motor control, braking).",
            "The robot loop is perceive -> estimate state -> plan -> act -> correct under uncertainty. AI agents now follow the same loop.",
            "VLA models extend vision-language models to output actions (end-effector poses, joint velocities, gripper states) as tokens.",
            "The EU AI Act sorts AI by risk: unacceptable (banned), high, limited, minimal. Safety components of machinery are high risk and need a conformity assessment before deployment.",
        ],
        "equations": [eq.RTC_DELAY],
        "lab": {
            "id": "EX02",
            "what": "ROS 2 node that subscribes to /my_topic, doubles the number and republishes.",
            "why": "Publish/subscribe, callbacks, decoupled nodes.",
            "where": "Any ROS 2 pipeline (sensor -> processing -> actuator).",
        },
        "ap": [
            {
                "q": "Why is high average performance not enough for hard real-time robotics?",
                "outline": [
                    "Hard real-time means a missed deadline is a failure, not a slowdown. Correctness depends on when the result arrives.",
                    "An average hides the tail: GC, page faults, interrupts and scheduler preemption create rare but long delays (jitter).",
                    "Control loops assume a fixed sample period; a late command acts on stale state and can destabilise the loop (oscillation, falls, collisions).",
                    "What matters is a bounded WCET: RTOS or PREEMPT_RT, priority scheduling, no dynamic allocation in the loop.",
                    "Example: a 1 kHz motor loop on time 99.9% of the time still misses about one deadline every second.",
                ],
                "answer": "A general-purpose OS optimises throughput, producing long-tail latencies. In hard real-time robotics each control output is only correct if it arrives before its deadline. A balance controller designed for a fixed sample time receives a late update and applies a command computed from old state; the effective loop delay grows, the phase margin shrinks, and a stable-on-average loop can oscillate or diverge. A single missed cycle can mean a fall. The guarantee needed is about the worst case: an RTOS gives bounded WCET via deterministic priority scheduling, bounded interrupt latency and predictable memory. Hard loops run on a microcontroller RTOS or PREEMPT_RT Linux; heavy but tolerant work (perception, planning) runs on the general-purpose side.",
            },
            {
                "q": "VLA latency in high-frequency control, and how to mitigate it",
                "outline": [
                    "Large transformers take tens to hundreds of ms per inference (about 1-10 Hz); motor control needs 100-1000 Hz.",
                    "Problems: actions based on stale observations, no time to react to disturbances, motion stops and starts at each prediction.",
                    "Mitigation 1 - hierarchy: the VLA proposes slow targets (System 2), a fast low-level controller tracks them (System 1, PID/impedance).",
                    "Mitigation 2 - action chunking with asynchronous execution (real-time chunking, RTC): predict several future actions, execute while the next chunk is computed.",
                    "Mitigation 3 - faster models: distillation, quantisation, smaller VLAs (SmolVLA), fewer denoising steps, edge GPU. Always keep an independent safety layer.",
                ],
                "answer": "A VLA closes the loop through a very large network whose inference time is far longer than the motor control period, so the robot effectively runs at a few hertz with jerky motion and stale observations. The standard fix separates timescales: the VLA runs slowly and outputs targets or action chunks, while a fast deterministic controller tracks them at high rate (e.g. GR00T N1: System 2 at 10 Hz, System 1 at 120 Hz). Action chunking amortises inference (predict H steps, execute while the next chunk is computed); RTC keeps the new chunk consistent with committed actions. On the model side, distillation, quantisation and flow heads with fewer integration steps cut latency. Because the model is still slow and can be wrong, it must be wrapped in fast safety limits that do not depend on it.",
            },
            {
                "q": "EU AI Act, high-risk robotics: technical measures for the conformity assessment",
                "outline": [
                    "High-risk systems need evidence, before deployment, that risks are identified, controlled and tested.",
                    "Risk management and testing: hazard analysis, validation in simulation and on real hardware, robustness tests on edge cases and out-of-distribution inputs.",
                    "Deterministic fallback: safe stop, simplex architecture (a verified controller takes over outside the AI's safe envelope), hardware E-stop.",
                    "Human oversight: a human in or on the loop who can monitor, override or stop the system.",
                    "Verification and documentation: formal verification or runtime monitors (e.g. CBFs) for safety-critical parts, logging, technical documentation, data governance. Then CE marking and post-market monitoring.",
                ],
                "answer": "Under the AI Act, an AI system that is a safety component of machinery is high risk. Before market placement the provider must show conformity with obligations on risk management, data quality, documentation, transparency, human oversight, accuracy, robustness and cybersecurity. For a robotics engineer this becomes concrete: hazard analysis; validation in simulation and on real hardware including rare and adversarial cases; deterministic safeguards (velocity/force limits, geofencing, a CBF runtime safety filter, a fallback controller to a safe state); human supervision via E-stop, operator takeover or human-gated operation; formal verification or runtime monitors where possible; documented, bias-checked training data; traceable logs. All of it goes into the technical documentation for the conformity assessment, alongside harmonised machinery and functional-safety standards.",
            },
        ],
        "mcq": [
            {
                "q": "A video streaming pipeline can drop a frame without crashing anything, but a missed deadline in a motor control loop can destroy the hardware. Which real-time class does the motor loop belong to?",
                "options": ["Soft real-time", "Firm real-time", "Hard real-time", "Non-real-time"],
                "answer": 2,
                "why": "Hard real-time: a missed deadline is a system failure (motor control, braking). Soft only lowers quality; firm late results are useless but harmless.",
            },
            {
                "q": "A 1 kHz motor control loop finishes on time 99.9% of the time. About how often does it miss a deadline?",
                "options": ["Once per minute", "About once per second", "Once per hour", "Essentially never"],
                "answer": 1,
                "why": "0.1% of 1000 cycles per second is about one missed deadline every second. Averages hide the tail; what matters is bounded WCET.",
            },
            {
                "q": "A VLA needs 200 ms per inference but the motor loop runs at 500 Hz. Which mitigation keeps fast control while using the VLA?",
                "options": [
                    "Run the VLA at 500 Hz on a bigger GPU",
                    "Hierarchy: VLA proposes slow targets, a fast PID/impedance controller tracks them at high rate",
                    "Disable the motor safety limits so the VLA is trusted",
                    "Run the VLA only once per minute",
                ],
                "answer": 1,
                "why": "Separate timescales: slow System 2 (VLA targets) + fast System 1 (low-level tracking), optionally with action chunking / RTC and an independent safety layer.",
            },
            {
                "q": "Under the EU AI Act, an AI safety component of a robot is classified as high risk. What must exist before deployment?",
                "options": [
                    "Only a terms-of-service agreement",
                    "A conformity assessment with risk management, testing, human oversight, documentation and CE marking",
                    "Nothing, robots are exempt",
                    "A disclaimer in the user manual",
                ],
                "answer": 1,
                "why": "High-risk systems need documented evidence of risk management, robustness testing, oversight and verification before market placement, then CE marking and post-market monitoring.",
            },
        ],
    },
    {
        "id": "S2",
        "kind": "seminar",
        "title": "ROS 2 architecture: host vs microcontroller, QoS, sim-to-real",
        "takeaways": [
            "ROS 2 makes robot software easier: communication, code reuse and separation of concerns through nodes and packages. It runs on many robots. It is middleware, not an operating system.",
            "Host computer (Ubuntu + PREEMPT_RT) runs perception and planning; a microcontroller with an RTOS (Zephyr, FreeRTOS) runs sub-millisecond motor and sensor loops.",
            "DDS QoS: reliable for commands and states; best effort for high-rate sensor streams over Wi-Fi.",
            "Simulation lets you crash safely and run many experiments in parallel (testing, RL training).",
            "Launch files start and stop a whole stack of nodes.",
        ],
        "equations": [],
        "lab": {
            "id": "EX02",
            "what": "ROS 2 node that subscribes to /my_topic, doubles the number and republishes.",
            "why": "Publish/subscribe, callbacks, decoupled nodes.",
            "where": "Any ROS 2 pipeline (sensor -> processing -> actuator).",
        },
        "ap": [
            {
                "q": "Quadruped tasks: host computer or microcontroller?",
                "outline": [
                    "Microcontroller (STM32/ESP32 + RTOS): the 1 kHz torque and commutation loop for the 12 BLDC motors. Hard real-time, needs deterministic timing and direct hardware access.",
                    "Host computer (amd64/arm64 + GPU): LiDAR point cloud processing at 10 Hz and the visual SLAM network at 30 FPS. Compute- and memory-hungry but tolerates jitter.",
                    "Failure mode of a 1 kHz loop in a Python ROS 2 node on desktop Ubuntu: non-deterministic timing from the scheduler, the GIL, garbage collection, DDS serialisation and USB/network latency.",
                    "Consequence: uneven torque, motor vibration or overheating, unstable gait and falls.",
                ],
                "answer": "Tasks split by compute needs and deadline strictness. Motor commutation at 1 kHz has a 1 ms deadline every cycle; missing one disturbs motor current and leg dynamics, so it belongs on a dedicated microcontroller with an RTOS. LiDAR at 10 Hz and SLAM at 30 FPS are heavy but soft real-time, so they run on the host CPU/GPU under Linux with ROS 2. Running the motor loop in a Python node on standard Ubuntu fails because nothing bounds its timing: kernel preemption, the GIL, GC pauses, DDS serialisation and link latency make the loop irregular, delivering stale or uneven torque - vibration, poor tracking, instability, falls.",
            },
            {
                "q": "Topic, service or action for each manipulator requirement",
                "outline": [
                    "Camera RGB stream -> Topic: continuous one-to-many publish/subscribe, no reply needed; best-effort QoS is fine because the next frame replaces a dropped one.",
                    "Is the gripper closed? -> Service: a short synchronous request/response query with an immediate answer.",
                    "6-second trajectory with abort -> Action: a long-running goal with feedback (progress) and cancellation, so motion can stop when an obstacle appears.",
                ],
                "answer": "A topic fits the camera: continuous data to any number of subscribers, no reply; best-effort QoS avoids retransmitting outdated frames. Checking gripper state is a single quick question, so a service fits - but a service blocks and cannot be interrupted. A 6-second trajectory is a long-running goal: an action provides a goal request, periodic feedback and a result, and crucially cancellation, so a safety node can preempt the motion the moment an obstacle enters the workspace.",
            },
            {
                "q": "The sim-to-real gap for a humanoid walking policy",
                "outline": [
                    "Simplified physical factors: actuator dynamics (delay, torque limits, backlash, bandwidth), contact and friction models, sensor noise and latency, mass/inertia/CoM errors.",
                    "The policy overfits to the exact simulated physics; small real differences push it into states it never saw, and it falls.",
                    "Technique: domain randomisation - randomise friction, masses, motor strength, delays and sensor noise during training so the policy works across a range of physics, including the real one.",
                    "Alternatives: system identification, actuator networks, observation noise and latency injection, teacher-student training with privileged information.",
                ],
                "answer": "Simulators model motors as ideal torque sources, contacts as soft rigid bodies with tuned friction, sensors as perfect and instant, and mass/inertia as exact. A policy trained in one simulated world exploits those exact dynamics and falls immediately on the real robot. Domain randomisation gives every episode or parallel robot different friction, masses, motor gains, latencies, sensor noise and pushes, so the policy learns a strategy robust across the whole range - ideally one that includes the real robot. Complementary methods bring the simulator closer to the hardware (system identification, learned actuator models).",
            },
        ],
        "mcq": [
            {
                "q": "Which interface should a 6-second robot-arm trajectory with obstacle abort use in ROS 2?",
                "options": ["Topic", "Service", "Action", "Parameter"],
                "answer": 2,
                "why": "An action is a long-running goal with feedback and cancellation - exactly the abort requirement. A service would block; a topic has no result/cancel semantics.",
            },
            {
                "q": "A high-rate camera stream over Wi-Fi should use which DDS QoS?",
                "options": ["Reliable", "Best effort", "Transient local", "Volatile with deadline"],
                "answer": 1,
                "why": "Best effort for high-rate sensor streams: a dropped frame is replaced by the next one. Commands and states need reliable delivery.",
            },
            {
                "q": "Why does running a 1 kHz motor loop in a Python ROS 2 node on desktop Ubuntu fail?",
                "options": [
                    "Python is too slow to compute torque",
                    "Nothing bounds its timing: scheduler preemption, GIL, GC, DDS serialisation and link latency cause jitter and missed deadlines",
                    "ROS 2 does not support Python",
                    "The motors refuse Python commands",
                ],
                "answer": 1,
                "why": "The loop needs hard real-time guarantees; a general-purpose OS and the Python runtime produce long-tail latencies. Use a microcontroller + RTOS for the motor loop.",
            },
            {
                "q": "A humanoid walking policy trained in one fixed simulator falls immediately on the real robot. The standard fix is:",
                "options": [
                    "Train longer in the same simulator",
                    "Domain randomisation: vary friction, masses, motor gains, delays and sensor noise during training",
                    "Disable all sensors on the real robot",
                    "Use a smaller robot",
                ],
                "answer": 1,
                "why": "The policy overfits to exact simulated physics. Randomising physics parameters makes reality just one more variation in the training distribution.",
            },
        ],
    },
    {
        "id": "S3",
        "kind": "seminar",
        "title": "ROS 2 namespaces, kinematics, PID control",
        "takeaways": [
            "Kinematics is the geometry of motion. Forward kinematics (FK): joint configuration -> end-effector pose. Inverse kinematics (IK): desired pose -> configuration. The Jacobian maps joint velocities to end-effector velocities.",
            "Dynamics is the causes of motion (F = ma, torques).",
            "PID controls many systems: CNC toolheads, robot joints, quadcopter attitude, adaptive cruise control.",
            "Namespaces prefix every topic/service/parameter so identical nodes run side by side; each Node action is its own OS process (isolation).",
        ],
        "equations": [eq.JACOBIAN, eq.PID],
        "lab": {
            "id": "EX03",
            "what": "MuJoCo differential-drive robot with torque-controlled wheels and an IMU, steered by a PID controller.",
            "why": "Closing a feedback loop on simulated dynamics; tuning P, I and D.",
            "where": "Wheel speed and heading control, joint control, drones.",
        },
        "ap": [
            {
                "q": "Namespaces, process isolation and network diagnostics in ROS 2",
                "outline": [
                    "A namespace prefixes every topic, service and parameter name (e.g. /turtlesim1/turtle1/cmd_vel vs /turtlesim2/turtle1/cmd_vel), so identical nodes run side by side without collisions.",
                    "One launch file can start many copies of the same robot software for multi-robot setups.",
                    "Each node launched as a Node action runs in its own OS process: a crash in one does not take down the others; each has its own memory and parameters.",
                    "Discovery failures: run ros2 doctor (with --report), ros2 multicast send/receive tests, check ROS_DOMAIN_ID matches.",
                ],
                "answer": "ROS 2 communication is name-based. Without namespaces two turtlesim nodes would both use /turtle1/cmd_vel and commands would reach both robots. Namespaces turn relative names into unique global names, separating the graphs even with identical code - the same mechanism lets a fleet share a network. The launch system starts each node as a separate process, giving isolation (separate memory, independent failure, independent parameters) while communication still goes through DDS/Zenoh. If discovery fails, ros2 doctor checks the environment, network and middleware; multicast tests check discovery traffic; typical causes are a mismatched ROS_DOMAIN_ID, a firewall, or blocked multicast.",
            },
            {
                "q": "Why forward kinematics is unique but inverse kinematics is not",
                "outline": [
                    "FK is a function: composing the joint transforms gives exactly one end-effector pose per joint configuration.",
                    "IK inverts a nonlinear trigonometric map that is not one-to-one: different configurations reach the same pose (elbow up vs down, 'lefty'/'righty' on a 2-link arm).",
                    "Redundant robots (n > m) have infinitely many solutions: a continuous self-motion manifold.",
                    "IK can also have no solution (target outside the workspace) and gets ill-conditioned near singularities where the Jacobian loses rank.",
                ],
                "answer": "FK multiplies a fixed chain of homogeneous transforms, one per joint - deterministic, so a given Theta maps to a single pose x = f(Theta). The reverse is not a function: sines and cosines let distinct angle combinations produce the same position (law of cosines gives two elbow angles of opposite sign). With more joints than task dimensions (7-DoF arm, 6-DoF pose) there is a continuum of solutions. Outside the workspace there is no solution, and near singularities solutions merge and the Jacobian becomes singular. Practical IK therefore uses numerical methods plus a choice criterion: closest to current configuration, joint-limit avoidance, collision avoidance.",
            },
            {
                "q": "Why PD leaves a steady-state error against gravity and PID does not",
                "outline": [
                    "Gravity is a constant disturbance torque (mj_inverse gave about 1.73 N m to hold the pendulum at 45 deg).",
                    "PD at rest: velocity is zero so the D term is zero; only the P term can push back and it needs an error: Kp*e = tau_gravity, so e = tau_gravity / Kp != 0.",
                    "The integral term accumulates error over time and keeps growing until it alone supplies the holding torque, so at steady state e = 0.",
                    "Trade-offs: integral windup and overshoot. Alternative: feedforward gravity compensation from inverse dynamics plus PD.",
                ],
                "answer": "At equilibrium the pendulum is still, so the D term contributes nothing and the motor must still cancel gravity. With PD only Kp*e remains, so a nonzero torque requires a nonzero error; a larger Kp shrinks but never removes it. Adding Ki*integral(e) dt changes this: as long as any error remains the integral keeps growing, and it stops only when e = 0, at which point the stored integral equals the holding torque. PID thus removes steady-state error, at the cost of slower settling, possible overshoot and windup when the actuator saturates (needs anti-windup clamping). A model-based alternative is feedforward gravity compensation via mj_inverse plus PD for the remaining error.",
            },
        ],
        "mcq": [
            {
                "q": "Which equation maps joint velocities to end-effector velocities?",
                "options": [
                    r"\dot{x} = J(\theta)\,\dot{\theta}",
                    r"F = ma",
                    r"u(t) = K_p e(t) + K_i\int_0^t e(\tau)\,d\tau + K_d \frac{de(t)}{dt}",
                    r"l_{t,i} = l_{t-1,i} + \log\frac{p(m_i \mid z_t, x_t)}{1 - p(m_i \mid z_t, x_t)} - l_0",
                ],
                "latex": True,
                "answer": 0,
                "why": "The Jacobian J(theta) maps joint velocities to end-effector velocities: x_dot = J(theta) theta_dot.",
            },
            {
                "q": "A pendulum held at 45 degrees needs 1.73 N m against gravity. Why does a PD controller settle with a nonzero error?",
                "options": [
                    "The D term is zero at rest and the P term needs an error to produce torque: e = tau_g / Kp != 0",
                    "Because Kp is always zero",
                    "Because gravity is not constant",
                    "Because the encoder is broken",
                ],
                "answer": 0,
                "why": "At rest D = 0, so only Kp*e can cancel gravity, requiring e != 0. The PID integral term removes this steady-state error.",
            },
            {
                "q": "Why is forward kinematics unique while inverse kinematics is not?",
                "options": [
                    "FK composes fixed transforms (a function); IK inverts a nonlinear trigonometric map with many solutions (elbow up/down, self-motion manifolds) or none outside the workspace",
                    "Because FK uses matrices",
                    "Because IK is slower",
                    "They are both unique",
                ],
                "answer": 0,
                "why": "x = f(Theta) is deterministic; the reverse is one-to-many, possibly empty, and ill-conditioned near singularities.",
            },
            {
                "q": "Two turtlesim instances on one network both react to the same commands. The fix is to launch each in its own:",
                "options": ["QoS profile", "Namespace", "Bag file", "URDF"],
                "answer": 1,
                "why": "A namespace prefixes every topic/service/parameter (/turtlesim1/turtle1/cmd_vel), so identical nodes run side by side without collisions.",
            },
        ],
    },
    {
        "id": "S4",
        "kind": "seminar",
        "title": "State estimation: Bayes filter, Kalman filter, belief",
        "takeaways": [
            "State estimation infers what cannot be measured directly (pose, velocity) from noisy data. With a well-known state, choosing the control is easy.",
            "Belief bel(x_t) is a probability distribution over states, not a single guess.",
            "Bayes filter = prediction with the control (motion model) + correction with the measurement (measurement model), then normalisation (eta). Relies on the prior belief, controls and measurements under the Markov assumption.",
            "Kalman filter (KF): linear models with Gaussian noise, belief = mean + covariance. Optimal and very fast, but continuous and unimodal only.",
            "EKF linearises nonlinear models with Jacobians; UKF uses sigma points (less linearisation error). Nonparametric filters (histogram, particle) represent any belief shape, including multimodal, at higher compute cost.",
        ],
        "equations": [eq.BAYES_RULE, eq.BAYES_FILTER],
        "lab": {
            "id": "EX04",
            "what": "Discrete Bayes filter: predict with a transition matrix, correct with measurement likelihoods, normalise.",
            "why": "The core Bayes filter on a finite state space.",
            "where": "Histogram and grid localization, door example.",
        },
        "ap": [
            {
                "q": "Door example: is 98.3% belief good?",
                "outline": [
                    "It depends on the cost of being wrong: 98.3% means a 1.7% chance of acting on a false state - fine for opening a door, too risky for safety-critical decisions.",
                    "The number is only as good as the models: it assumes correct sensor/motion probabilities and independent measurements (Markov assumption); correlated sensor errors make the filter overconfident.",
                    "The belief came from only two noisy readings (P(sense open | open) = 0.6 is a weak sensor), so more measurements would raise it further.",
                    "A Bayes filter never reaches 100%. Engineers set thresholds per task; safety-critical systems add independent checks.",
                ],
                "answer": "After two 'sense open' updates the belief that the door is open is 0.983. Whether that is good depends on context: the decision cost (a 1.7% chance of being wrong may be acceptable for a bumped robot, not for a surgical robot or a car); the trust in the model (if the real sensor is worse than modelled or consecutive readings are correlated, the filter is overconfident and 98.3% on paper may be much less in reality); and the weak sensor, so more readings would push the belief closer to 1 at the cost of time. A good answer judges the belief against the task's risk tolerance and never treats it as certainty.",
            },
            {
                "q": "EKF linearisation: strengths, limitations, failure points",
                "outline": [
                    "Strengths: handles nonlinear motion and measurement models with KF machinery; compact (mean + covariance), fast, polynomial in state size; works well when nonlinearity is mild and uncertainty small.",
                    "Limitations: first-order Taylor expansion around the mean is only locally accurate; large uncertainty or strong nonlinearity gives linearisation error; Jacobians must be derived; belief stays unimodal Gaussian.",
                    "Failure points: divergence and overconfident inconsistent covariance; wrong data association cannot be undone; global localization and the kidnapped robot problem cannot be solved (single hypothesis).",
                    "Alternatives: UKF (sigma points), iterated EKF, particle filters.",
                ],
                "answer": "The EKF replaces linear matrices A, B, C with Jacobians G and H of the nonlinear functions evaluated at the current estimate. When models are near-linear within the uncertainty region this is accurate and efficient - the workhorse for localization and early SLAM. The weakness is linearising at the mean: if the uncertainty ellipse is large the true function curves away from the tangent, biasing the prediction; the filter can report small covariance while wrong (inconsistency) and then reject correct measurements as outliers - divergence. A single Gaussian cannot represent 'either here or there', cannot do global localization or recover from a kidnap, and is fragile under ambiguous data association. UKF propagates sigma points through the true nonlinear function; particle filters drop the Gaussian assumption entirely.",
            },
            {
                "q": "Gaussian vs nonparametric filters: trade-offs and when to use each",
                "outline": [
                    "Gaussian (KF/EKF/UKF): compact, fast, scale to high-dimensional states, exact or near-exact for linear-Gaussian systems; but unimodal, sensitive to linearisation, need a good initial estimate.",
                    "Nonparametric (histogram/particle): represent any distribution, including multiple hypotheses and non-Gaussian noise; handle global localization and kidnapping; arbitrary nonlinear models need no Jacobians; but compute and memory grow with resolution/particle count, scale poorly with state dimension, suffer particle deprivation.",
                    "Use Gaussian for tracking with a known start, high-rate sensor fusion (IMU + odometry + GPS), large state vectors.",
                    "Use nonparametric for global localization, ambiguous or symmetric environments, strongly nonlinear or multimodal problems in low dimensions (x, y, theta).",
                ],
                "answer": "Gaussian filters summarise belief with mean + covariance; the update is a handful of matrix operations, so they run at high rates and dominate inertial navigation and sensor fusion. The price is the single-bell-curve assumption, which fails in ambiguous worlds, strong nonlinearity or unknown initial pose. Nonparametric filters (grid cells or particles) can hold several hypotheses and use any models - the standard for global localization (MCL) - but their cost grows roughly exponentially with state dimension and they risk particle deprivation. Practical split: a particle filter for global localization on a map, an EKF/UKF for high-rate fusion once the pose is known.",
            },
        ],
        "mcq": [
            {
                "q": "Which equation is Bayes' rule?",
                "options": [
                    r"p(x \mid y) = \frac{p(y \mid x)\, p(x)}{p(y)}",
                    r"bel(x_t) = \eta\, p(z_t \mid x_t)\, \overline{bel}(x_t)",
                    r"K_t = \bar{\Sigma}_t C_t^\top (C_t \bar{\Sigma}_t C_t^\top + Q_t)^{-1}",
                    r"u(t) = K_p e(t) + K_i\int_0^t e(\tau)\,d\tau + K_d \frac{de(t)}{dt}",
                ],
                "latex": True,
                "answer": 0,
                "why": "Bayes rule: posterior proportional to likelihood times prior, p(x|y) = p(y|x)p(x)/p(y).",
            },
            {
                "q": "Which filter can recover from a kidnapped robot (teleported to an unknown pose)?",
                "options": ["EKF", "Kalman filter", "UKF", "MCL (particle filter) with random particle injection"],
                "answer": 3,
                "why": "Gaussian filters are unimodal with a single hypothesis and cannot relocalise; MCL can, if it resamples and injects random particles.",
            },
            {
                "q": "In the door example the belief reaches 98.3% that the door is open. The best interpretation is:",
                "options": [
                    "The door is certainly open",
                    "High, but judged against the task's risk tolerance and model trust - a Bayes filter never reaches 100% and correlated sensor errors make it overconfident",
                    "The sensor is perfect",
                    "The filter is broken",
                ],
                "answer": 1,
                "why": "Belief depends on decision cost and model quality; weak/correlated sensors violate the Markov assumption and inflate confidence.",
            },
            {
                "q": "Gaussian vs nonparametric filters: when do you pick a particle filter?",
                "options": [
                    "For high-rate IMU+GPS fusion with a known start",
                    "For global localization, ambiguous/symmetric environments, or multimodal low-dimensional problems",
                    "Never, they are obsolete",
                    "For 100-dimensional state vectors",
                ],
                "answer": 1,
                "why": "Nonparametric filters handle multiple hypotheses and global localization but scale poorly with dimension; Gaussian filters suit tracking with a known start.",
            },
        ],
    },
]
