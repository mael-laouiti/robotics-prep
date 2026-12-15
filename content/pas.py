"""PA01 and PA02 content: assignment recap + likely essay questions + MCQs."""
from . import equations as eq

PAS = [
    {
        "id": "PA01",
        "kind": "pa",
        "title": "Monte Carlo Localization (particle filter)",
        "recap_intro": "PA01 is a particle filter that localizes a robot from landmark range/bearing measurements, driven by stdin commands (SEED, MAP, PARTICLES, NOISE_ODOM, NOISE_SENS, LANDMARK, ODOM, SENSE, RESAMPLE, ESTIMATE). Expect essay questions asking you to explain a step and why it is done that way.",
        "recap": [
            "Deterministic randomness (LCG + Box-Muller): a linear congruential generator (a = 1103515245, c = 12345, m = 2^31) is the only random source, so the autograder gets identical output. Box-Muller turns two uniforms into one standard normal (cosine branch, exactly 2 draws). Why: reproducible tests and debugging; a real system would use a proper RNG.",
            "Initialisation (PARTICLES M): M particles spread uniformly over the map, x, y, theta drawn per particle (theta in [-pi, pi)), weights 1/M. Why: global localization - with no prior, the belief is uniform.",
            "Prediction (ODOM v w dt): velocity motion model; each particle gets its own noisy controls v + sigma_v*z and w + sigma_w*z (4 draws per particle), then forward-Euler x += v*dt*cos(theta), y += v*dt*sin(theta), theta += w*dt (wrapped). Why: sampling the motion model spreads the cloud exactly where odometry uncertainty says the robot could be.",
            "Correction (SENSE id d phi): range-bearing likelihood. For each particle predict the measurement to the known landmark: d_pred = distance, phi_pred = atan2(dy, dx) - theta; weight *= N(d - d_pred; sigma_d) * N(wrap(phi - phi_pred); sigma_phi). Why: this is p(z|x), the Bayes correction step; multiplying the two Gaussians assumes independent range and bearing noise. Unknown landmark ids are ignored.",
            "Angle wrapping: bearings and headings wrapped to [-pi, pi]. Why: a residual of 359 deg would be treated as huge when it is really -1 deg, wrongly killing good particles.",
            "Resampling (RESAMPLE): low-variance/systematic. Normalise weights, draw one random r in [0, 1/M), take M evenly spaced pointers r + k/M along the cumulative weights; the pointer only moves forward, so it runs in O(M). If all weights underflow to 0, fall back to uniform. Weights reset to 1/M. Why: focuses particles on likely regions; one random number loses fewer good particles than M independent draws, and with equal weights it keeps every particle.",
            "Estimate (ESTIMATE): mean of x and y, circular mean of theta = atan2(sum sin theta, sum cos theta). Why: averaging +179 and -179 linearly gives 0 (the opposite direction); the circular mean gives 180. An unweighted mean is right after resampling because all weights are equal then.",
        ],
        "experiments": [
            "Kidnapped robot (test_kidnapped.py): 500 particles converge on pose A (2, 2) to under 1 m error after 10 rounds; the robot is moved to B (8, 8); after 50 more rounds the estimate is still more than 5 m off. Standard MCL cannot recover - resampling cannot create particles where none exist. Fix: random particle injection or augmented MCL.",
            "Linear complexity (test_benchmark.py): going from 100 to 10,000 particles multiplies one ODOM + SENSE + RESAMPLE round's time by about 100 (asserted between 50 and 300) - confirms O(M) per update.",
            "Reference cases 01-06 checked each command against exact outputs; unit tests covered LCG values, angle wrapping, initialisation, ODOM draws, SENSE weights and RESAMPLE edge cases (dominant particle takes over; zero-sum fallback keeps every particle; exactly one LCG draw).",
        ],
        "equations": [eq.BAYES_FILTER],
        "essay": [
            {
                "q": "Explain the particle filter cycle: predict -> weight -> resample -> estimate. The particle set is the belief.",
                "points": [
                    "Predict: sample the motion model per particle with noisy controls (forward-Euler update).",
                    "Weight: multiply each particle's weight by the measurement likelihood p(z|x) (product of range and bearing Gaussians).",
                    "Resample: low-variance/systematic resampling focuses particles on likely regions; weights reset to 1/M.",
                    "Estimate: mean of x, y and circular mean of theta. The weighted particle set is the belief bel(x_t).",
                ],
            },
            {
                "q": "Why low-variance resampling?",
                "points": [
                    "Runs in O(M) with a single random draw (pointer only moves forward along cumulative weights).",
                    "Lower variance than M independent draws - loses fewer good particles.",
                    "With equal weights it keeps every particle; zero-sum weights fall back to uniform.",
                ],
            },
            {
                "q": "Why the circular mean and angle wrapping?",
                "points": [
                    "Angles are periodic: linear arithmetic breaks at +/- pi (+179 and -179 would average to 0 instead of 180).",
                    "Wrapping residuals to [-pi, pi] prevents a 359 deg residual from killing good particles.",
                    "Circular mean: atan2(sum sin theta, sum cos theta).",
                ],
            },
            {
                "q": "Why a seeded LCG?",
                "points": [
                    "Determinism for autograding and debugging: the LCG (a=1103515245, c=12345, m=2^31) is the only random source, so output is identical across runs.",
                    "Box-Muller converts two uniforms into one standard normal (cosine branch, exactly 2 draws).",
                    "It would never be used in production - a proper RNG there.",
                ],
            },
            {
                "q": "How does the number of particles M trade off?",
                "points": [
                    "More particles: better accuracy and robustness, but cost grows linearly (O(M) per ODOM+SENSE+RESAMPLE round - benchmark showed ~100x time for 100x particles).",
                    "Too few particles lead to particle deprivation: resampling can wipe out all particles near the truth.",
                ],
            },
            {
                "q": "Limits of the particle filter implemented in PA01",
                "points": [
                    "Kidnapping: cannot recover without random particle injection (demonstrated: >5 m error after teleport).",
                    "Particle deprivation with finite M.",
                    "Overconfident weights when sensor noise is underestimated.",
                    "Cost grows in high-dimensional state spaces.",
                ],
            },
            {
                "q": "How did you use AI (from your AI_LOG)?",
                "points": [
                    "Claude for build plans, reviews and bug lists.",
                    "You wrote the filter logic yourself and used the explanations to understand the sensor model.",
                ],
            },
        ],
        "mcq": [
            {
                "q": "In PA01, why is a seeded LCG the only random source?",
                "options": [
                    "It is the fastest RNG",
                    "Determinism: the autograder gets identical output for reproducible tests and debugging",
                    "Because Box-Muller requires it",
                    "To save memory",
                ],
                "answer": 1,
                "why": "LCG (a=1103515245, c=12345, m=2^31) + Box-Muller give fully reproducible randomness; production would use a proper RNG.",
            },
            {
                "q": "Why does PA01 use the circular mean for theta in ESTIMATE?",
                "options": [
                    "It is cheaper",
                    "Angles are periodic: linearly averaging +179 and -179 gives 0 (opposite direction) instead of 180",
                    "Because the LCG cannot produce angles",
                    "To avoid resampling",
                ],
                "answer": 1,
                "why": "Circular mean atan2(sum sin, sum cos) handles the wrap-around at +/- pi correctly.",
            },
            {
                "q": "In the kidnapped-robot test, why does standard MCL stay >5 m wrong after the teleport?",
                "options": [
                    "The map changed",
                    "Resampling only copies existing particles - no particle exists near the new true pose, and weights still sum to 1",
                    "Too many particles",
                    "The LCG broke",
                ],
                "answer": 1,
                "why": "Fix: random particle injection or augmented MCL (w_fast < w_slow triggers injection).",
            },
            {
                "q": "Going from 100 to 10,000 particles in PA01 multiplies one update round's time by about 100. This confirms",
                "options": [
                    "O(1) complexity",
                    "O(M) linear complexity per ODOM + SENSE + RESAMPLE round",
                    "O(M^2) complexity",
                    "Exponential complexity",
                ],
                "answer": 1,
                "why": "Low-variance resampling draws one random and moves a single pointer forward - O(M) per round.",
            },
        ],
    },
    {
        "id": "PA02",
        "kind": "pa",
        "title": "Teacher and Student: BC -> DAgger (block pushing)",
        "recap_intro": "PA02 is planar block pushing: a scripted Teacher pushes a block to a goal, and a small MLP Student learns from it, first with Behavioral Cloning and then with disagreement-gated DAgger. It is the practical version of Seminar 10.",
        "recap": [
            "World and observation: end effector (EE), block and goal positions. RESET puts the EE at the origin and draws block and goal (4 LCG draws). The observation is relative: s = (block - EE, goal - block). Why relative: the policy generalises across absolute positions - only task-relative geometry matters.",
            "Physics (STEP): the action (vx, vy) is clamped to speed <= 1 m/s, the EE moves by v*dt (dt = 0.1 s), and if the moved EE is within r_c = 0.15 m of the not-yet-moved block, the block moves by kappa*v*dt (kappa = 0.8). Quasi-static pushing: no forces, just contact geometry.",
            "Teacher (scripted expert): two phases with a P-controller (K_p = 2). Approach: if far from the block, aim at a point 0.5*r_c behind the block on the side away from the goal. Push: once in contact, aim at a point m_o = 0.15 m past the goal so the push does not slow near it. Output clamped. Why: a simple, reliable expert whose actions label every state.",
            "Student network (MLP): 4 inputs -> H tanh hidden units -> 2 linear outputs. Weights start as 2U - 1 (6H LCG draws, row-major), biases zero. Why tanh hidden + linear output: nonlinear features with unbounded continuous velocity outputs for regression.",
            "Behavioral Cloning (COLLECT + TRAIN_BC): run K Teacher episodes, recording (s, a*) before every step (goal checked before each step, so no samples at the goal). Train with full-batch gradient descent on MSE L = 1/(2N) sum ||a_hat - a*||^2, hand-written backprop (tanh derivative 1 - h^2), all gradients from the same weights before updating.",
            "Covariate shift appears: the Student drives, makes small errors, reaches states the Teacher never visited (e.g. EE beside the block instead of behind it) and fails. Benchmark: BC success rate about 0.5.",
            "DAgger (DAGGER K T tau E lr): the Student drives (physics follows the Student's clamped action). In each visited state ask the Teacher for its label; gate: store (s, a_teacher) only if u = ||a_student(clamped) - a_teacher|| >= tau. After K episodes, retrain once on the aggregated dataset. Why gate: stores labels only where the Student is wrong, saving expert queries and data. Why compare the clamped action: that is what was actually executed.",
            "Evaluation (EVAL): success rate over K Student episodes, judged on the final state (block within eps_g = 0.08 m of the goal).",
        ],
        "experiments": [
            "BC vs DAgger benchmark (test_benchmark.py): same prefix (seed 2026, H = 16, 50 Teacher episodes, BC training) branched into 3 DAgger rounds for tau = 0, 0.15, 0.5. BC landed in the expected 0.5-0.7 range; DAgger with tau = 0 beat BC; gated DAgger was never worse. Higher tau adds fewer labels per round. Monotonicity is not asserted because rollouts differ after round 1.",
            "Drift/shove test (test_drift.py): mid-push the EE is teleported 0.2 m sideways + 0.1 m backwards. The Teacher recovers in 40/40 episodes (the shove is recoverable); BC recovers in under half (2-17 of 40 depending on seed); one DAgger round on shoved episodes improves recovery in every seed tried - a direct demonstration of covariate shift and how DAgger fixes it.",
            "Design detail: a purely sideways shove made even the Teacher fail (its approach brushes the block from the side), so a backward component was added.",
        ],
        "equations": [eq.BC_LOSS],
        "essay": [
            {
                "q": "Why does BC fail and DAgger help?",
                "points": [
                    "Training states come from the Teacher's distribution, test states from the Student's - covariate shift.",
                    "Errors compound: BC error O(eps T^2); DAgger labels the states the Student actually visits, so error becomes O(eps T).",
                    "PA02 numbers: BC success ~0.5; DAgger with tau = 0 beat BC; the shove test showed BC recovering in under half of 40 episodes vs 40/40 for the Teacher, improved by DAgger in every seed.",
                ],
            },
            {
                "q": "What does the DAgger threshold tau trade off?",
                "points": [
                    "Low tau: more labels stored (more expert queries, more data, maybe better coverage); tau = 0 is plain DAgger.",
                    "High tau: fewer, more targeted labels (only where the Student is wrong) but possibly missed corrections.",
                    "Compare the clamped action: that is what was actually executed; large raw outputs that clamp to the same action are not real disagreement.",
                ],
            },
            {
                "q": "Why is DAgger easy in PA02 but hard on real robots?",
                "points": [
                    "The Teacher is a script: instant, tireless, safe - it can label every visited state.",
                    "A human expert is slow and tired, and letting a bad Student drive a real robot is risky.",
                    "Hence HG-DAgger: the human only takes over when they see danger.",
                ],
            },
            {
                "q": "Why relative observations and clamped actions?",
                "points": [
                    "Relative observation s = (block - EE, goal - block): generalises across absolute positions - only task-relative geometry matters.",
                    "Clamping the action to speed <= 1 m/s matches the executed action; the DAgger gate compares clamped actions.",
                ],
            },
            {
                "q": "Backprop and training: how does TRAIN_BC work?",
                "points": [
                    "MSE loss L = 1/(2N) sum ||a_hat - a*||^2, full-batch gradient descent.",
                    "Chain rule through the linear output and the tanh hidden layer (derivative 1 - h^2).",
                    "All gradients computed from the same weights before updating; the gradient-check test verified derivatives numerically.",
                ],
            },
            {
                "q": "Multimodality in PA02: is MSE a problem here?",
                "points": [
                    "The Teacher is deterministic, so MSE is fine in PA02.",
                    "With multiple human demonstrators, MSE would average modes (left + right = straight into the obstacle) - use GMM/diffusion/chunking.",
                ],
            },
            {
                "q": "Engineering decisions from your REVIEW_RESPONSES",
                "points": [
                    "You rejected two LLM review items with technical reasons: the int/float type annotation (PEP 484 numeric tower) and the double goal check (one stops before a step at the goal, the other counts success on the last step).",
                ],
            },
        ],
        "mcq": [
            {
                "q": "Why does PA02 use a relative observation s = (block - EE, goal - block)?",
                "options": [
                    "To make the network smaller",
                    "So the policy generalises across absolute positions - only task-relative geometry matters",
                    "Because absolute coordinates are noisy",
                    "To avoid using the goal",
                ],
                "answer": 1,
                "why": "Relative observations let one policy work regardless of where the block and goal are drawn.",
            },
            {
                "q": "In PA02's DAgger gate, why compare the clamped Student action to the Teacher label?",
                "options": [
                    "Raw outputs are always larger",
                    "The clamped action is what was actually executed; large raw outputs that clamp to the same action are not real disagreement",
                    "Clamping makes training faster",
                    "The Teacher only outputs clamped actions",
                ],
                "answer": 1,
                "why": "Gate: store (s, a_teacher) only if ||a_student_clamped - a_teacher|| >= tau - labels only where the Student is wrong.",
            },
            {
                "q": "The shove test teleports the EE 0.2 m sideways + 0.1 m backwards mid-push. Results: Teacher 40/40, BC 2-17/40, +1 DAgger round improves every seed. This demonstrates",
                "options": [
                    "The physics is wrong",
                    "Covariate shift: BC fails on states the Teacher never visited; DAgger labels the Student's own visited states",
                    "The LCG is broken",
                    "The goal check is wrong",
                ],
                "answer": 1,
                "why": "BC error compounds O(eps T^2); DAgger reduces it to O(eps T) by training on the learner's state distribution.",
            },
            {
                "q": "Why is a purely sideways shove a bad test design in PA02?",
                "options": [
                    "It is too small",
                    "Even the Teacher fails: its approach brushes the block from the side - so a backward component was added to make the shove recoverable",
                    "It breaks the LCG",
                    "It makes the block disappear",
                ],
                "answer": 1,
                "why": "A good test needs the failure to be recoverable by the expert, otherwise DAgger has nothing to label.",
            },
        ],
    },
]
