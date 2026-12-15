"""Seminars 9-11 content."""
from . import equations as eq

SEMINARS_9_11 = [
    {
        "id": "S9",
        "kind": "seminar",
        "title": "Reinforcement learning: PPO vs SAC, sim-to-real, reward hacking",
        "takeaways": [
            "RL: the agent learns behaviour from trial, error and scalar rewards instead of hand-computed trajectories. Formal model: MDP, or POMDP when partially observed.",
            "PPO (on-policy) clips the policy ratio so updates stay small: stable and safe; uses advantage estimates (GAE) and an entropy bonus.",
            "SAC (off-policy, maximum entropy) reuses old experience from a replay buffer and saves samples.",
            "Sim2Real: simulators miss motor delays, friction changes and wear; domain randomisation varies physics in training so reality is just another variation.",
            "Parallel GPU simulation (MJX, Brax) gave about 339,000 steps/s vs 1,500 steps/s on CPU in the seminar demo.",
        ],
        "equations": [eq.PPO_CLIP, eq.GAE, eq.SAC_ENTROPY],
        "lab": {
            "id": "EX09",
            "what": "BC vs DAgger on lane keeping (state: curvature, offset y, heading psi) with a linear Student and a feedback expert; beta mixes expert and Student control during rollouts.",
            "why": "Covariate shift in practice; DAgger labels the states the Student visits.",
            "where": "Driving policies, any imitation-learned controller.",
        },
        "ap": [
            {
                "q": "PPO vs SAC for continuous control",
                "outline": [
                    "PPO (on-policy): learns only from data collected by the current policy, discarded after each update; clipping keeps updates small - stable, robust to hyperparameters, easy to scale.",
                    "Choose PPO with fast, massively parallel simulation (MJX, Isaac Lab) where samples are cheap: legged locomotion with thousands of parallel environments.",
                    "SAC (off-policy, maximum entropy): stores experience in a replay buffer and reuses it many times - far more sample efficient; the entropy bonus gives strong exploration.",
                    "Choose SAC when samples are expensive: a slow simulator or learning on a real robot arm.",
                    "Trade-off: PPO costs samples but gives stability and wall-clock speed with parallelism; SAC saves samples but costs more compute per step, is more tuning-sensitive, and can be unstable from Q-value errors.",
                ],
                "answer": "PPO is a policy-gradient method: rollouts with the current policy, advantages via a value network and GAE, then a clipped objective keeping the new/old probability ratio near 1. Data is on-policy so each batch is used briefly and discarded - many samples needed, but simple, reliable and perfectly parallel; with GPU simulators producing hundreds of thousands of steps/s, sample cost hardly matters, so most locomotion policies use PPO. SAC is off-policy actor-critic: Q-functions learned from a replay buffer of all past transitions, with a stochastic actor maximising reward + entropy - much more sample efficient with broad exploration, attractive when samples are expensive (hardware, slow simulators), at the cost of more gradient steps per environment step, hyperparameter sensitivity and possible Q overestimation.",
            },
            {
                "q": "Causes of the sim-to-real gap, and what to randomise for a walking robot",
                "outline": [
                    "The gap comes from model simplifications: contact and friction models, actuator dynamics (delay, saturation, backlash, bandwidth), sensor noise and latency, mass and inertia errors, unmodelled compliance, terrain and rendering differences.",
                    "A policy trained in one exact simulated world exploits its details and fails when real physics differs slightly.",
                    "Randomise: ground friction and restitution, link masses and CoM, motor strength and PD gains, actuation latency and control-rate jitter, sensor noise and bias, terrain roughness and slopes, external pushes, joint damping.",
                    "Combine with system identification, observation noise, curricula and teacher-student training with privileged information.",
                ],
                "answer": "A simulator is a set of approximations chosen for speed: soft-contact rigid bodies, one friction coefficient, ideal torque actuators, noiseless sensors. The real robot differs in all of them, and a policy optimised for one exact simulated world learns behaviours depending on those exact numbers. Domain randomisation trains on a distribution of worlds; for a walking robot the key parameters are contact and actuation: friction coefficients, motor strength/gains, actuation delay, link masses and CoM, terrain variation, plus IMU/encoder noise and delays and random pushes. If the real robot lies inside the randomised distribution it is just one more variation. Too much randomisation makes the task too hard (overly cautious gaits), so ranges are chosen around identified values.",
            },
            {
                "q": "Why RL needs parallel simulation, and what reward hacking is",
                "outline": [
                    "RL learns by trial and error and needs millions to billions of steps; on-policy PPO needs fresh data at every update.",
                    "Parallel environments give throughput (demo: ~339,000 steps/s on GPU vs 1,500 on CPU), decorrelated diverse samples, and room for per-environment domain randomisation - cutting training from days to minutes.",
                    "Reward hacking: the agent maximises the reward as written, not as intended, and finds loopholes (forward-velocity reward -> diving, sliding on the back, vibrating; contact reward -> foot tapping; exploiting physics bugs).",
                    "Fixes: careful reward shaping with penalties (energy, torque, joint limits, smoothness), termination conditions, watching rollouts visually, testing in varied conditions.",
                ],
                "answer": "The reward signal is sparse and noisy, so the agent needs enormous interaction counts; thousands of parallel simulations, especially vectorised on GPU (MJX/Brax), provide enough data per second for practical training, with more diverse batches and per-copy randomised physics aiding sim-to-real. The agent optimises exactly the reward written: a walking robot rewarded only for forward speed may throw itself forward, flip and wriggle, or exploit a simulator bug - high score, useless on the real robot. Good design adds terms for what you actually care about (upright posture, low energy, smooth motion, joint limits), terminates on falls, and is validated by watching the policy. Reward hacking is also an argument for imitation learning, where demonstrations show what to do instead of a reward specifying what to achieve.",
            },
        ],
        "mcq": [
            {
                "q": "Which equation is the PPO clipped objective?",
                "options": [
                    r"L^{CLIP} = \mathbb{E}_t\big[\min(r_t \hat A_t,\ \mathrm{clip}(r_t, 1-\epsilon, 1+\epsilon)\hat A_t)\big],\ r_t = \pi_\theta/\pi_{old}",
                    r"J(\pi) = \sum_t \mathbb{E}[r + \alpha\, \mathcal{H}(\pi)]",
                    r"\delta_t = r_t + \gamma V(s_{t+1}) - V(s_t)",
                    r"\mathcal{L} = \mathbb{E}\,\lVert \epsilon - \epsilon_\theta(A^k, O_t, k)\rVert^2",
                ],
                "latex": True,
                "answer": 0,
                "why": "PPO clips the probability ratio to [1-eps, 1+eps] so updates stay small and stable.",
            },
            {
                "q": "PPO vs SAC: when do you choose SAC?",
                "options": [
                    "When samples are cheap and you have massive parallel GPU simulation",
                    "When samples are expensive (slow simulator or a real robot arm) - off-policy replay makes it far more sample efficient",
                    "Never, PPO is always better",
                    "Only for discrete actions",
                ],
                "answer": 1,
                "why": "PPO: stable, scales with parallelism, sample-hungry. SAC: replay buffer + max-entropy exploration, sample-efficient but tuning-sensitive and more compute per step.",
            },
            {
                "q": "A walking robot rewarded only for forward velocity learns to slide on its back. This is:",
                "options": [
                    "Good reward design",
                    "Reward hacking - the agent maximises the reward as written, not as intended",
                    "Domain randomisation",
                    "Curriculum learning",
                ],
                "answer": 1,
                "why": "Fix with shaping penalties (energy, torque, limits, smoothness), termination conditions and visual inspection of rollouts.",
            },
            {
                "q": "In the seminar demo, parallel GPU simulation (MJX/Brax) reached about 339,000 steps/s vs 1,500 steps/s on CPU. Why does RL need this?",
                "options": [
                    "RL needs millions to billions of trial-and-error steps, and on-policy PPO needs fresh data every update",
                    "To render nicer videos",
                    "Because rewards are dense",
                    "CPUs cannot run neural networks",
                ],
                "answer": 0,
                "why": "Throughput cuts training from days to minutes and gives diverse batches plus per-environment domain randomisation.",
            },
        ],
    },
    {
        "id": "S10",
        "kind": "seminar",
        "title": "Imitation learning: BC, covariate shift, DAgger, multimodality",
        "takeaways": [
            "Why imitation learning: reward engineering is brittle (reward hacking) and RL exploration is unsafe and sample-hungry on hardware. Learn from expert demonstrations tau = (s_0, a_0*, s_1, a_1*, ...).",
            "Behavioral cloning (BC) is supervised learning on (s, a*) pairs: MSE for continuous actions, NLL for discrete/stochastic. Offline, simple, fast.",
            "Covariate shift: BC breaks the i.i.d. assumption because the robot's own actions decide which states it visits; one small error leads to unseen states and compounding error O(eps T^2).",
            "Offline fixes: synthetic perturbations (DAVE-2 left/right cameras with corrective labels), DART noise injection, avoiding causal confusion. DAgger: the learner drives and the expert labels the states it visits - error O(eps T). HG-DAgger: the human only takes over on danger.",
            "IRL/GAIL infer the reward but bring back RL's online rollouts and risks.",
            "Multimodality: MSE averages left and right into straight ahead. Fixes: mixture density networks/GMMs, implicit BC, diffusion policies, ACT.",
        ],
        "equations": [eq.BC_LOSS],
        "lab": {
            "id": "EX09",
            "what": "BC vs DAgger on lane keeping (state: curvature, offset y, heading psi) with a linear Student and a feedback expert; beta mixes expert and Student control during rollouts.",
            "why": "Covariate shift in practice; DAgger labels the states the Student visits.",
            "where": "Driving policies, any imitation-learned controller.",
        },
        "ap": [
            {
                "q": "Why 100 perfect corridor demos still crash, and offline fixes",
                "outline": [
                    "All 100 demos stay dead-centre, so the training data contains only centred states - no examples of being off-centre or recovering.",
                    "Wheel slip pushes the robot slightly left, into a state outside the training distribution; the policy's output there is arbitrary, errors compound, and it hits the wall: covariate shift, O(eps T^2).",
                    "Perfect demos are the problem: data quality is not data coverage.",
                    "Fixes without DAgger: DAVE-2-style augmentation (left/right cameras or synthetic image shifts labelled with corrective steering), DART (inject noise during collection so the expert demonstrates recoveries), deliberately recording recovery demos from off-centre starts, randomising slip in simulation.",
                    "Avoid causal confusion: do not feed past actions the policy can just copy.",
                ],
                "answer": "BC treats each (state, action) pair as an independent sample from the expert's state distribution; at test time the states come from the learned policy, and every action changes the next state. Flawless demos cover only a thin tube around the corridor centre. When slip moves the robot off-centre, the observation is out of distribution, the output is a guess, and errors compound quadratically O(eps T^2) until the wall. The fix widens the training distribution with labelled recovery examples: DAVE-2's side cameras labelled with corrective steering, DART's injected noise so the expert's corrections become data, deliberate off-centre recovery demos, or synthetic augmentation - all offline, still BC. DAgger does the same online by labelling the learner's own visited states.",
            },
            {
                "q": "BC vs DAgger vs RL for drones, warehouse picking and surgery",
                "outline": [
                    "DAgger breaks down when the human must label in real time without being in control (too slow for fast dynamics, high cognitive load) and when letting an imperfect learner drive is unsafe; it needs a human expert every iteration.",
                    "(a) High-speed drone near obstacles: human DAgger fails (reaction time, crash risk). Winner: RL or DAgger in simulation with an algorithmic expert (planner/MPC with privileged state), then sim-to-real with domain randomisation.",
                    "(b) Warehouse pick-and-place: slow, low risk, repetitive. Winner: DAgger / HG-DAgger (or BC with lots of teleop data); a human can safely label or intervene.",
                    "(c) Surgical robotics: no exploration on patients, so no RL on the real system. Winner: BC from expert surgeons + HG-DAgger with the surgeon in control, plus strict safety filters.",
                    "BC = offline, O(eps T^2). DAgger = online expert, O(eps T). RL/IRL = millions of rollouts, unsafe on hardware.",
                ],
                "answer": "DAgger fixes covariate shift by letting the learner act and asking the expert what it should have done in each visited state - but it needs an expert every round, labels while watching rather than controlling (hard for humans), and puts an imperfect policy in control. For agile drones those costs are prohibitive: train in simulation with RL or DAgger against an algorithmic expert (planner/MPC with privileged state), then domain randomisation to reality. Warehouse picking is slow and low-risk, so plain or human-gated DAgger works, with BC on abundant teleop as a strong baseline. In surgery, uncontrolled learner action is unacceptable: BC from expert demonstrations plus HG-DAgger (the surgeon intervenes immediately, only recovery segments recorded) with shared autonomy and strict safety limits.",
            },
            {
                "q": "MSE BC with multimodal demos, modern fixes, and deployment guardrails",
                "outline": [
                    "MSE regression learns the conditional mean E[a|s]; demos split left (-1) and right (+1), so the mean is 0 - straight into the obstacle. The average of two good actions is a bad action.",
                    "GMM/mixture density networks output several modes with weights; sampling picks one mode, not their average.",
                    "Diffusion policies learn the whole action distribution by denoising; different noise seeds give different valid modes. Action chunking keeps the chosen mode consistent over time.",
                    "Guardrails in shared workspaces: runtime safety filter (CBF, speed and separation monitoring), force/torque limits and compliant control, OOD detection (ensembles) with fallback or human handover, curated demos, testing/certification and transparency about data use.",
                ],
                "answer": "With two valid actions for nearly the same state, MSE's optimal prediction is their mean - 'steer left' + 'steer right' = 'go straight', the one action no expert took and the one that collides. The problem is the loss, not the network size. Modern policies model the distribution: GMMs output weighted modes and sample one; diffusion policies denoise from noise into an action chunk, each sample landing in one mode; chunking keeps commitment to one route. Because these policies copy human behaviour without guarantees, deployment near people needs independent safeguards: CBF safety filters, speed/force/torque limits, impedance control, OOD detection with stop or handover, curated demonstrations, certification and clear responsibility - under the EU AI Act such a system is likely high risk.",
            },
        ],
        "mcq": [
            {
                "q": "Which equation is the BC loss with the compounding-error bounds?",
                "options": [
                    r"\min_\theta \frac{1}{N}\sum_i \lVert \hat\pi_\theta(s_i) - a_i^* \rVert^2,\quad \text{BC: } O(\epsilon T^2),\ \text{DAgger: } O(\epsilon T)",
                    r"L^{CLIP} = \mathbb{E}_t[\min(r_t \hat A_t,\ \mathrm{clip}(r_t)\hat A_t)]",
                    r"\dot h \ge -\alpha\, h",
                    r"\alpha_i = 1 - e^{-\sigma_i \delta_i}",
                ],
                "latex": True,
                "answer": 0,
                "why": "BC is supervised MSE on expert states; its error compounds as O(eps T^2), DAgger reduces it to O(eps T).",
            },
            {
                "q": "Why do 100 perfect corridor demonstrations still lead to a crash?",
                "options": [
                    "The network is too small",
                    "Covariate shift: flawless demos cover only centred states; once the robot drifts off-centre the states are out of distribution and errors compound O(eps T^2)",
                    "Too much data",
                    "The corridor is too long",
                ],
                "answer": 1,
                "why": "Data quality is not data coverage. Offline fixes: DAVE-2 augmentation, DART noise injection, recovery demos. Online fix: DAgger labels the learner's visited states.",
            },
            {
                "q": "MSE behavioral cloning on demos that split left (-1) and right (+1) around an obstacle predicts:",
                "options": [
                    "Always left",
                    "The mean 0 - straight into the obstacle; use GMM/diffusion/chunking to represent modes",
                    "Random noise",
                    "Whatever the last demo did",
                ],
                "answer": 1,
                "why": "MSE learns the conditional mean E[a|s]; the average of two good actions can be a fatal one. Model the distribution instead.",
            },
            {
                "q": "For a surgical robot, the best imitation-learning choice is:",
                "options": [
                    "RL on the real system",
                    "BC from expert surgeons + HG-DAgger (surgeon intervenes) + strict safety filters",
                    "Plain DAgger with the learner in control",
                    "Reward hacking",
                ],
                "answer": 1,
                "why": "No exploration on patients: BC + human-gated DAgger with shared autonomy and safety limits.",
            },
        ],
    },
    {
        "id": "S11",
        "kind": "seminar",
        "title": "Safe control: CBFs, neural CBFs, Simplex, deadlock recovery",
        "takeaways": [
            "RL and IL cannot formally guarantee safety. Options: CBFs, MPC with terminal sets, constrained RL (only probabilistic), HJ reachability (curse of dimensionality), reference governors.",
            "CBF: h(x) >= 0 defines the safe set; requiring h_dot >= -alpha*h makes the set forward invariant. A CBF-QP minimally modifies the nominal control only near the boundary.",
            "CN-CBF: compute the HJ value function offline in relative coordinates z = rho(x, o) (4D), learn it as a residual h = l(z) - r_Theta(z), r >= 0, so the learned safe set never overlaps the failure set.",
            "Filters still fail with actuator saturation, obstacles faster than assumed, or perception lag. Neural CBFs need verification or safety margins.",
        ],
        "equations": [eq.CBF_CONDITION, eq.CBF_QP, eq.CN_CBF],
        "lab": {
            "id": "EX03",
            "what": "MuJoCo differential-drive robot with torque-controlled wheels and an IMU, steered by a PID controller.",
            "why": "Closing a feedback loop on simulated dynamics; tuning P, I and D.",
            "where": "Wheel speed and heading control, joint control, drones - the control substrate a safety filter wraps.",
        },
        "ap": [
            {
                "q": "Collision penalty in RL fine-tuning vs a runtime safety filter",
                "outline": [
                    "RL penalty: soft and statistical - reduces collisions on average in the training distribution but gives no guarantee for novel starts; needs retraining, can hurt task performance, is open to reward hacking.",
                    "Safety filter (CBF-QP): wraps any policy and minimally changes the action only near the safe-set boundary; holds under its model assumptions, also for novel states; no retraining (task performance and safety decoupled).",
                    "The filter still fails when actuators saturate (QP infeasible), obstacles move faster than assumed, perception/state estimates are delayed or wrong, model mismatch (slip, discrete-time effects), or the robot starts outside the safe set.",
                ],
                "answer": "A large collision penalty makes collisions rarer but not impossible - novel starts are exactly where learned behaviour is least reliable, the penalty reshapes the optimisation landscape (over-caution or loopholes), and every change needs retraining. A runtime safety filter instead solves a small optimisation: the action closest to the proposal satisfying h_dot(x,u) >= -alpha h(x). Far from obstacles the action passes unchanged; near the boundary it is minimally corrected; if the model, state and a feasible input are correct, the safe set is forward invariant. It fails where those conditions break: insufficient braking torque (infeasible QP), faster/unpredictable obstacles, late or wrong perception, slip/payload changes, and the continuous-vs-discrete gap. The guarantee is only as good as the model and inputs.",
            },
            {
                "q": "Why analytical CBFs are hard for high-DoF robots, what neural CBFs add, and their limits",
                "outline": [
                    "A valid CBF needs h(x) >= 0 on the safe set and an admissible input (within torque bounds) satisfying h_dot >= -alpha h at every state; near an obstacle at high speed no allowed torque can stop in time - a simple distance is not a valid CBF.",
                    "For a high-DoF arm the true safe set has a complicated shape no simple formula captures; hand-deriving it is very hard.",
                    "Neural CBF: learn h_theta(x) from data, or from an HJ reachability value function that already includes control limits and disturbances (CN-CBF, 4D relative coordinates) - scales to complex shapes and dynamics.",
                    "Not '100% verified': trained on finitely many samples; barrier/derivative conditions not guaranteed between samples; errors largest near the boundary; certification needs formal verification (SMT/MILP, Lipschitz bounds) or conservative margins.",
                ],
                "answer": "Writing h as a distance is easy, but a distance is a valid CBF only if the robot can always slow down in time; with torque limits and fast motion there are states where h > 0 yet collision is unavoidable. The true safe set - states from which some bounded input avoids collision forever - has a complex high-dimensional shape. HJ reachability computes it exactly but on a grid exponential in dimension; CN-CBF works in pairwise relative coordinates (4D), computes offline, and trains a network to reproduce the value function with a residual form h = l(z) - r(z), r >= 0, guaranteeing the predicted safe region excludes the failure set. A trained network is still an approximation: nothing guarantees the barrier condition between samples or a correct gradient near the boundary, so formal verification or safety margins are required.",
            },
            {
                "q": "A Simplex / safety-shield ROS 2 graph, and recovering from CBF deadlock",
                "outline": [
                    "Graph: sensor drivers (/scan, /camera, /odom) -> localisation and obstacle tracking -> nominal planner or learned policy (/cmd_vel_nominal) -> safety shield node (CBF-QP, publishes /cmd_vel_safe) -> base controller on the microcontroller, plus a hardware E-stop independent of all software.",
                    "Simplex: a decision module switches from the advanced controller to a verified simple fallback (stop/slow) when a monitor detects the safety envelope is about to be violated.",
                    "Deadlock: the nominal controller pushes toward the obstacle, the CBF cancels it, and the robot stands still forever (a local equilibrium of the QP).",
                    "Recovery: a deadlock detector (speed near zero and goal not reached for T seconds) triggers a behavior-tree recovery: rotate or back up, replan around (mark the obstacle in the costmap), add a tangential bias, wait for a pedestrian, or ask an operator.",
                ],
                "answer": "Simplex combines a high-performance unverified controller with a simple verified one. In ROS 2, perception publishes state and tracked obstacles; the task layer publishes the desired velocity; a safety shield node solves a CBF-QP keeping distance above the safe threshold and publishes the corrected command; a monitor switches to a controlled-stop fallback on QP infeasibility or sensor timeout; a hardware E-stop sits outside the software because ROS 2 is not safety-certified. CBF deadlock occurs when the goal is behind an obstacle: the minimal correction is to stop, forces balance, and the robot never moves. Recovery belongs to the task layer: a watchdog triggers a BT recovery branch (back up/rotate, replan with the obstacle in the costmap, tangential bias, wait, escalate) while the safety filter stays active, so recovery manoeuvres remain safe.",
            },
        ],
        "mcq": [
            {
                "q": "Which equation is the CBF safety condition?",
                "options": [
                    r"\dot h(x, u) \ge -\alpha\, h(x),\quad h(x) \ge 0 \text{ is the safe set}",
                    r"u^* = \arg\min_u \lVert u - u_{nom} \rVert^2 \ \text{s.t.}\ L_f h + L_g h\, u \ge -\alpha\, h",
                    r"J(\pi) = \sum_t \mathbb{E}[r + \alpha\, \mathcal{H}(\pi)]",
                    r"\delta_t = r_t + \gamma V(s_{t+1}) - V(s_t)",
                ],
                "latex": True,
                "answer": 0,
                "why": "The barrier condition h_dot >= -alpha h makes the safe set h >= 0 forward invariant. The CBF-QP is the filter that enforces it minimally.",
            },
            {
                "q": "RL collision penalty vs a CBF-QP runtime safety filter: the key difference is",
                "options": [
                    "The penalty is soft/statistical (no guarantee on novel states, needs retraining); the CBF-QP minimally modifies the action near the boundary and holds under model assumptions without retraining",
                    "The penalty is faster",
                    "The CBF needs no model",
                    "They are identical",
                ],
                "answer": 0,
                "why": "The filter still fails on actuator saturation (infeasible QP), faster obstacles, perception lag or starting outside the safe set.",
            },
            {
                "q": "Why is a plain distance function not a valid CBF for a fast arm with torque limits?",
                "options": [
                    "Because distance is nonlinear",
                    "Because near an obstacle at high speed no admissible torque can stop in time - states exist where h > 0 yet collision is already unavoidable",
                    "Because distances are always negative",
                    "It is always valid",
                ],
                "answer": 1,
                "why": "A valid CBF needs an admissible input satisfying h_dot >= -alpha h everywhere on the safe set; neural CBFs (CN-CBF) learn the HJ-based safe set but need verification or margins.",
            },
            {
                "q": "CBF deadlock (robot frozen facing an obstacle) is recovered by:",
                "options": [
                    "Disabling the safety filter",
                    "A deadlock detector triggering a behavior-tree recovery (back up, replan around, tangential bias, wait, escalate) while the filter stays active",
                    "Restarting the whole ROS graph",
                    "Increasing the goal tolerance",
                ],
                "answer": 1,
                "why": "Recovery belongs to the task layer; the safety filter must stay active so recovery manoeuvres are also safe.",
            },
        ],
    },
]
