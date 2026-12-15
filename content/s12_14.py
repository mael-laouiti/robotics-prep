"""Seminars 12-14 content."""
from . import equations as eq

SEMINARS_12_14 = [
    {
        "id": "S12",
        "kind": "seminar",
        "title": "3D vision: NeRF, 3D Gaussian Splatting, SAM, feed-forward 3D",
        "takeaways": [
            "NeRF represents a scene as F_theta(x, d) -> (sigma, c): density depends only on position (multi-view consistency), colour also on viewing direction; the whole scene lives in the network weights.",
            "Rendering: ray r(t) = o + t d per pixel, N stratified samples, alpha_i = 1 - exp(-sigma_i delta_i), transmittance T_i, weights w_i = T_i alpha_i; colour = sum w_i c_i (Beer-Lambert). The same weights give expected depth (sum w_i t_i) and opacity (sum w_i).",
            "Positional encoding (Fourier features sin/cos at 2^k frequencies) fixes spectral bias; too many frequencies give noise and floaters.",
            "NeRF limits: slow (~40M MLP queries for one 640x480 image at 128 samples/ray), assumes opaque diffuse static surfaces (fails on glass, mirrors, moving objects), minutes of per-scene training.",
            "3DGS: millions of explicit anisotropic Gaussians (mean, covariance Sigma = RSS^T R^T, opacity, SH colour), tile-based rasterisation at 100+ FPS. Faster than NeRF, more memory.",
            "SAM/SAM 2/SAM 3: promptable segmentation (points, boxes, text); SAM 2 tracks through video, SAM 3 does open-vocabulary concepts. Feed-forward 3D (DUSt3R, MASt3R, VGGT) predicts pointmaps and poses in one pass.",
        ],
        "equations": [eq.NERF_RENDER, eq.NERF_OUTPUTS, eq.POSITIONAL_ENCODING, eq.GAUSS_3DGS],
        "lab": {
            "id": "EX10",
            "what": "Tiny NeRF: rays, stratified sampling, alpha compositing (weights, opacity, depth), Fourier vs linear features, gradient descent on colour weights.",
            "why": "NeRF rendering maths end to end; why positional encoding is needed (a linear model cannot make bright-in-the-middle).",
            "where": "3D reconstruction, depth from images for grasping.",
        },
        "ap": [
            {
                "q": "NeRF and a transparent glass beaker",
                "outline": [
                    "Beer-Lambert NeRF assumes straight rays and opaque diffuse matter; glass transmits, refracts and reflects - violating the model.",
                    "Through the beaker cameras see the refracted background, so the network explains those pixels with density behind the glass or none at the glass: low opacity at the beaker, expected depth jumps to the table/background behind it.",
                    "The beaker is invisible to the planner -> collision. Reflections can also create phantom surfaces or holes.",
                    "The striped calibration block is fine: opaque, diffuse, and Fourier positional encoding captures its sharp stripes.",
                    "Detect before collision: spread-out or multimodal ray weights (high depth variance), disagreeing views, SAM/VLM detecting 'glass beaker' where there is no geometry, comparison with other sensors, then slow force-controlled approach with tactile/force-torque sensing.",
                ],
                "answer": "NeRF models a pixel as light emitted along a straight ray attenuated by Beer-Lambert, fitting opaque matte surfaces where all cameras agree. A glass beaker breaks this: light passes through and bends, and each camera sees a different distorted background. The easiest explanation for those pixels is a nearly empty beaker volume with the background behind it, or floaters with view-dependent colour - so rendered opacity through the beaker is low and expected depth reports the table behind it. A grasp planner using that depth thinks the space is free and drives the gripper into the glass. Detection: ray weights spread or multimodal along such rays (high depth variance), inconsistent depths across views, semantic detection of 'beaker' with no geometry - then distrust the depth and approach slowly with force/tactile feedback. The striped block is the contrast: an opaque diffuse object whose high-frequency pattern positional encoding can represent.",
            },
            {
                "q": "NeRF vs 3DGS for 60 Hz visual servoing and long-horizon mapping on a Jetson Orin",
                "outline": [
                    "60 Hz eye-in-hand visual servoing -> 3DGS: rasterisation runs at 100+ FPS; NeRF needs ~40M MLP queries per frame and cannot reach 60 Hz; explicit Gaussians are easier to update locally.",
                    "Long-horizon warehouse mapping on a 64 GB Jetson Orin -> memory decides: NeRF compresses the scene into a few MB of weights but is slow to train/render and hard to update incrementally; 3DGS memory grows with millions of Gaussians across a large warehouse.",
                    "Reasonable answer: NeRF-style implicit (or hash-grid) maps for compact global mapping, or 3DGS with pruning, submaps and streaming to stay inside memory. State the trade-off: memory vs speed.",
                    "Both struggle with dynamic objects (people, forklifts) and need 4D extensions or masking.",
                ],
                "answer": "For visual servoing the controller needs a fresh rendering every control cycle, 60 times per second, from a moving camera. Vanilla NeRF queries an MLP at many samples along every ray (~40M network evaluations for 640x480 at 128 samples) - far too slow. 3DGS projects explicit Gaussians and blends them in tiles on the GPU at 100+ FPS, and local updates are quick. Warehouse mapping on embedded hardware is a different bottleneck: the map grows while memory is fixed. NeRF stores the scene implicitly in MB of weights - great for memory, but slow and awkward to update as the warehouse changes. 3DGS needs millions of Gaussians, so memory grows with mapped area and can exhaust the device. Pick based on the bottleneck: implicit/hybrid representations (or 3DGS with aggressive pruning and offloaded submaps) for memory-bound global mapping; 3DGS for local real-time perception. Both corrupt on moving objects unless masked or modelled over time.",
            },
            {
                "q": "A perception pipeline for 'pick up the bruised apple and put it in the compost bin'",
                "outline": [
                    "1. Capture multi-view calibrated RGB with poses from SLAM or a feed-forward model (VGGT/MASt3R) to initialise.",
                    "2. Build a 3DGS (or NeRF) of the bowl area and bin - geometry for grasping and collision checking.",
                    "3. Segment: SAM 3 with text prompts ('apple', 'bowl', 'compost bin') per view; SAM 2 tracks masks over video.",
                    "4. Lift to 3D: fuse masks into the 3D field (Feature-3DGS / per-Gaussian labels); multi-view voting gives a 3D object per apple.",
                    "5. Attribute grounding: a VLM (or classifier on crops) picks the bruised apple; ask the human if ambiguous.",
                    "6. Grasp and place: compute the apple's 3D pose and shape, plan a grasp and collision-free motion (MoveIt/OMPL), place in the bin, verify with a fresh observation.",
                    "Handle occlusion, specular fruit skin and moved objects by re-scanning.",
                ],
                "answer": "The command combines geometry, semantics and an attribute - no single model does all three. Capture calibrated multi-view RGB (poses from kinematics/SLAM or VGGT in milliseconds), build a fast 3DGS for dense depth, then run SAM 3 text-prompted segmentation per view with SAM 2 temporal tracking, lift masks into the 3D field (per-Gaussian labels, multi-view voting) so each apple becomes a 3D cluster, use a VLM/crop classifier to pick the bruised one (ask the human if ambiguous), then grasp-plan from the apple's 3D centroid/shape with collision geometry from the 3DGS depth, place in the bin, and re-observe to verify. Failure modes: occlusion between apples, specular skin, objects moving after the scan - refresh the map before the final motion.",
            },
        ],
        "mcq": [
            {
                "q": "Which equations are the NeRF alpha/transmittance/weights rendering model?",
                "options": [
                    r"\alpha_i = 1 - e^{-\sigma_i \delta_i},\ T_i = \prod_{j<i}(1-\alpha_j),\ w_i = T_i\alpha_i;\ \hat C = \sum w_i c_i,\ \hat D = \sum w_i t_i",
                    r"\Sigma = R S S^\top R^\top",
                    r"\gamma(p) = (\sin(2^0\pi p), \cos(2^0\pi p), \ldots)",
                    r"l_{t,i} = l_{t-1,i} + \log\frac{p}{1-p} - l_0",
                ],
                "latex": True,
                "answer": 0,
                "why": "Beer-Lambert alpha compositing: the same weights give colour, expected depth and opacity.",
            },
            {
                "q": "3DGS vs NeRF for 60 Hz eye-in-hand visual servoing: choose",
                "options": [
                    "NeRF, because it is more accurate",
                    "3DGS, because tile-based rasterisation reaches 100+ FPS while NeRF needs ~40M MLP queries per frame",
                    "Point cloud, because it is fastest",
                    "Occupancy grid",
                ],
                "answer": 1,
                "why": "Memory vs speed trade-off: NeRF is compact (MB weights) but slow; 3DGS is real-time but memory-hungry (millions of Gaussians).",
            },
            {
                "q": "A NeRF reconstruction of a scene with a transparent glass beaker most likely shows:",
                "options": [
                    "A perfect glass model",
                    "Low opacity at the beaker and expected depth jumping to the background behind it - the beaker is invisible to the planner",
                    "Nothing wrong, glass is diffuse",
                    "The beaker brighter than the wall",
                ],
                "answer": 1,
                "why": "Beer-Lambert NeRF assumes opaque diffuse matter; glass violates it. Detect via high depth variance / multimodal ray weights / SAM-VLM mismatch, then approach with force control.",
            },
            {
                "q": "Why does positional encoding (Fourier features) matter in NeRF?",
                "options": [
                    "It makes training faster",
                    "It fixes spectral bias so MLPs can represent sharp high-frequency detail (e.g. the striped calibration block); too many frequencies give noise and floaters",
                    "It compresses the weights",
                    "It removes the need for cameras",
                ],
                "answer": 1,
                "why": "gamma(p) = (sin(2^0 pi p), cos(2^0 pi p), ..., sin(2^(L-1) pi p), cos(2^(L-1) pi p)).",
            },
        ],
    },
    {
        "id": "S13",
        "kind": "seminar",
        "title": "Generative policies: diffusion, flow matching, world models, RL fine-tuning",
        "takeaways": [
            "Generative policies sample from p(action chunk | observation) instead of regressing the mean - avoiding the mode-averaging trap. Action chunking: predict H steps, execute E <= H, then replan.",
            "Diffusion policy denoises from pure noise over many steps (10-100). Flow matching (OT-CFM) learns a velocity field along straight noise-to-data paths, integrated in 4-10 Euler steps. Consistency/MeanFlow aim for 1-2 steps.",
            "NFE != Hz: latency includes perception, backbone, action head, CFG and transport.",
            "World models predict what happens next given actions (Cosmos 3, DreamZero, GR00T 2, V-JEPA 2). A pretty video does not mean control usefulness (WorldArena). Physics engines are explicit and inspectable; learned world models are rich but hallucinate.",
        ],
        "equations": [eq.DIFFUSION, eq.FLOW_MATCHING, eq.ACT_ENSEMBLING],
        "lab": {
            "id": "EX11",
            "what": "Mini VLA: scaled dot-product attention grounds a command to an object (plus attention entropy), discrete action tokens from bins, action chunking with ACT temporal ensembling, closed-loop rollout.",
            "why": "How VLAs ground language, tokenise actions and smooth execution.",
            "where": "VLAs (OpenVLA, ACT, pi0-style systems).",
        },
        "ap": [
            {
                "q": "Cable harness insertion: MSE BC vs 50-step DDPM vs 1-4 step flow/consistency",
                "outline": [
                    "MSE BC: one forward pass, easily within 15 ms, but averages the 'over' and 'under' routes into a path through the clip - snags. Rejected.",
                    "50-step DDPM: multimodal, but 50 network evaluations on an edge GPU cannot fit the 15 ms budget. Rejected for real time.",
                    "1-4 step flow/consistency policy: multimodal and few evaluations - the candidate to benchmark. Risks: lower sample quality and mode collapse with very few steps, harder training.",
                    "Camera bump of 10-15 cm: a pixel-based policy becomes out of distribution and stale extrinsics corrupt point clouds - mitigate with a wrist camera, viewpoint augmentation, or recalibration with a fiducial.",
                    "Profile end to end (capture + preprocessing + backbone + head NFEs x CFG + transport), worst-case/p99 latency not the mean; keep chunk rate separate from servo rate; choose small E or interruptible execution (RTC) because snags need fast reaction.",
                    "Straight vs curved: flow trained on straight lines averages overlapping paths into a curved marginal field; one Euler step returns the conditional mean (mode averaging again). Consistency/MeanFlow learn a direct jump to the endpoint, enabling 1-2 steps.",
                ],
                "answer": "Two valid routes and a hard 15 ms budget. A deterministic MSE policy is fast but learns the average path through the clip. A 50-step DDPM represents both routes but needs 50 network evaluations (doubled by CFG) - over budget on an onboard GPU. Flow matching and consistency policies need 1-4 evaluations, so they are the realistic candidate, though one-step generation can lose quality or collapse modes and training is harder. The 15 ms must be measured end to end with worst-case latency, and chunk rate kept separate from servo rate; execute few steps per chunk (small E) or use RTC, and fuse force sensing to react between chunks. The bumped camera is a separate risk: a fixed overhead camera policy sees a shifted image and goes out of distribution - use a wrist camera, viewpoint augmentation, or fiducial recalibration. Theoretically, conditional flow matching's straight paths overlap, so the learned marginal field curves and one big Euler step lands on the conditional mean; consistency/MeanFlow learn direct endpoint jumps, enabling 1-2 steps.",
            },
            {
                "q": "Laundry folding: physics engine only vs generative world model only",
                "outline": [
                    "Engineer A (MuJoCo/Newton): explicit, inspectable physics, massive parallel throughput, repeatable, no hallucination, exact contact for rigid parts and the robot. Blind spot: deformable cloth is hard to model and calibrate (stiffness, friction, self-collision, many fabrics) and visual diversity needs assets - a large sim-to-real gap for laundry.",
                    "Engineer B (world model): learns cloth appearance and dynamics from real video, synthesises varied lighting/fabrics without meshes, captures what engines struggle to simulate. Blind spot: no physical guarantees - can hallucinate contacts, break object permanence, drift over long horizons, and a policy can exploit its artefacts; cannot be the only evaluator.",
                    "Hallucinated failure: the video shows the shirt neatly folded although the gripper never grasped it, or a sleeve passes through itself; a visual judge scores success.",
                    "Answer: a hybrid, validated on real hardware.",
                ],
                "answer": "Physics engines give explicit, inspectable dynamics: thousands of parallel episodes, exact reproduction of failures, no invented outcomes - excellent for the robot's kinematics and rigid interactions. The fatal blind spot is cloth: many DoF, complex self-contact and friction, per-garment properties, plus the visual asset burden, so a policy trained only on simulated cloth meets dynamics and visuals it never saw. Video world models learn from huge real footage and can render realistic fabrics and capture behaviour hard to write as equations - but their outputs are statistically plausible, not physically constrained: over long horizons they drift, make objects appear or vanish, or show contact that never happened, and a policy plus an evaluator sharing the same artefacts can score excellently while performing poorly (WorldArena: visual quality does not predict control usefulness). The sound approach combines both - physics for structure and the robot, generative models for visual diversity and cloth priors - with real-hardware evaluation as the final reference.",
            },
            {
                "q": "RL fine-tuning a flow policy, and controller tug-of-war near a human",
                "outline": [
                    "Vanilla PPO does not drop in: it needs log pi(a|o) for the ratio, but a flow policy maps noise to action through a deterministic ODE - the likelihood needs an expensive change-of-variables integral, and there is no simple Gaussian noise to explore with.",
                    "ReinFlow: inject learnable noise into the flow steps (Markov chain with Gaussian steps, tractable likelihoods), then policy gradients. FPO: use the change in flow-matching loss as a likelihood-ratio surrogate. FQL: distil a one-step policy maximising a Q-function while staying close to the flow BC policy (no backprop through the ODE).",
                    "Tug-of-war: a post-hoc shield keeps overriding the same proposed mode while the policy keeps proposing it - oscillation, stalls, out-of-distribution states.",
                    "Soft in-loop guidance: a safety cost gradient steers the denoising (smooth, no guarantee). SafeFlowMatcher: certified CBF-based correction of the flow path. PACS: path-consistent filtering that changes execution (e.g. slowing) along the proposed path instead of fighting the mode.",
                ],
                "answer": "PPO compares action probabilities under new and old policies; a flow-matching head integrates a learned velocity field deterministically, so the likelihood requires tracking volume change along the whole path - expensive and fragile - and there is no per-step noise for exploration. ReinFlow adds learnable Gaussian noise at each integration step so generation becomes a Markov chain with tractable likelihoods; FPO uses the flow-matching loss change as a proxy in a clipped objective; FQL trains a one-step Q-maximising policy regularised toward the flow policy so gradients never cross the ODE. Near a human, a post-hoc shield causes tug-of-war: the policy proposes a trajectory, the shield modifies it last-minute, the robot jitters or enters unseen states. Soft guidance nudges samples toward safety during generation without a guarantee; SafeFlowMatcher adds a certified CBF correction to the flow itself; PACS keeps the path but changes execution timing. RL exploration itself belongs in simulation or under supervision, not next to a person.",
            },
        ],
        "mcq": [
            {
                "q": "Which equation is the flow-matching (OT-CFM) objective and Euler integration?",
                "options": [
                    r"x_\tau = (1-\tau)x_0 + \tau A;\ \mathcal{L} = \mathbb{E}\,\lVert v_\theta(x_\tau, O_t, \tau) - (A - x_0)\rVert^2",
                    r"A^k = \sqrt{\bar\alpha_k}\,A^0 + \sqrt{1-\bar\alpha_k}\,\epsilon;\ \mathcal{L} = \mathbb{E}\,\lVert\epsilon - \epsilon_\theta\rVert^2",
                    r"a_t = \frac{\sum_i w_i \tilde a_i}{\sum_i w_i},\quad w_i = e^{-\lambda i}",
                    r"u^* = \arg\min_u \lVert u - u_{nom} \rVert^2\ \text{s.t.}\ L_f h + L_g h\,u \ge -\alpha h",
                ],
                "latex": True,
                "answer": 0,
                "why": "Flow matching learns a velocity field along the straight noise-to-data path, integrated in few Euler steps (4-10 NFE).",
            },
            {
                "q": "Cable harness insertion with a 15 ms budget and two valid routes (over/under the clip): the best candidate is",
                "options": [
                    "MSE BC (1 pass, but averages both routes into the clip)",
                    "50-step DDPM (multimodal but too many NFEs)",
                    "1-4 step flow matching / consistency policy (multimodal, few evaluations) - benchmark end-to-end worst-case latency",
                    "A bigger backbone",
                ],
                "answer": 2,
                "why": "MSE mode-averages into the clip; DDPM at 50 steps cannot fit 15 ms; 1-4 step flow/consistency is the realistic real-time candidate.",
            },
            {
                "q": "A generative world model used for laundry shows the shirt folding itself without the gripper touching it. This is",
                "options": [
                    "Perfect simulation",
                    "Hallucination: learned world models are statistically plausible, not physically constrained - validate hybrids on real hardware",
                    "Domain randomisation",
                    "Curriculum learning",
                ],
                "answer": 1,
                "why": "World models can break object permanence and invent contacts; WorldArena showed visual quality does not predict control usefulness.",
            },
            {
                "q": "Why can't vanilla PPO be bolted onto a flow-matching policy?",
                "options": [
                    "Flow policies are too small",
                    "PPO needs log pi(a|o); a deterministic ODE mapping noise to action requires an expensive change-of-variables integral, and there is no per-step Gaussian noise to explore with",
                    "PPO only works on images",
                    "Flow policies have no actions",
                ],
                "answer": 1,
                "why": "Workarounds: ReinFlow (learnable noise per step), FPO (flow-loss surrogate), FQL (one-step distilled Q-policy).",
            },
        ],
    },
    {
        "id": "S14",
        "kind": "seminar",
        "title": "VLAs: architectures, action heads, latency, RECAP",
        "takeaways": [
            "VLAs: a pretrained VLM adapted to output actions. Discrete tokens (RT-2, OpenVLA 256 bins/DoF; FAST compresses with DCT + BPE): simple cross-entropy, but quantised and slow autoregressive decoding (1-6 Hz). Continuous heads (pi0/GR00T flow matching, OpenVLA-OFT L1): fast and smooth; OFT's L1 gives the median, not multimodal.",
            "Knowledge Insulation: stop_gradient so the action expert does not degrade the VLM's language skills. Dual-system: slow reasoning (System 2) + fast motor head (System 1).",
            "ACT temporal ensembling weights older chunks more (w_i = e^(-lambda i), i = 0 oldest) and can average incompatible modes. RTC inpaints the next chunk consistently with the committed prefix while executing asynchronously.",
            "RECAP (pi0.6*) is RL from real experience with advantage conditioning. Low attention entropy does not mean safe. Always add an independent safety envelope.",
        ],
        "equations": [eq.ATTENTION_ENTROPY, eq.ACT_ENSEMBLING, eq.RTC_DELAY],
        "lab": {
            "id": "EX11",
            "what": "Mini VLA: scaled dot-product attention grounds a command to an object (plus attention entropy), discrete action tokens from bins, action chunking with ACT temporal ensembling, closed-loop rollout.",
            "why": "How VLAs ground language, tokenise actions and smooth execution.",
            "where": "VLAs (OpenVLA, ACT, pi0-style systems).",
        },
        "ap": [
            {
                "q": "Bimanual kitting on a 24 GB GPU at 30 Hz: choose an architecture",
                "outline": [
                    "Choose C: VLM + flow-matching action expert with Knowledge Insulation (pi0.5 or SmolVLA-style stack).",
                    "Why C: continuous multimodal action chunks give smooth high-rate control, KI keeps the VLM's language following for novel instructions ('green tote, not the red one'), and a compact backbone fits 24 GB. Hit 30 Hz with chunking and asynchronous execution or RTC.",
                    "Reject A (autoregressive tokens): quantised actions and sequential decoding - OpenVLA ~1-6 Hz, pi0-FAST ~1.3 chunks/s, too slow and jerky for 30 Hz closed-loop control.",
                    "Reject B (OFT L1 regression): fast and accurate, but L1 predicts the conditional median, not multimodal grasps/routes - with varied item shapes it can average incompatible strategies.",
                    "Caveat for C: iterative integration steps and a complex training stack; benchmark end-to-end latency on the target GPU.",
                ],
                "answer": "Check each architecture against the requirements: novel language instructions, one 24 GB GPU, smooth 30 Hz control over many object shapes. Autoregressive discrete tokenization reuses next-token training and keeps semantic transfer, but decodes sequentially - a few Hz for OpenVLA, ~750 ms per one-second chunk for pi0-FAST - too slow and jerky, with quantisation error from uniform binning. Parallel L1 regression (OpenVLA-OFT) predicts the whole chunk in one pass and is very fast, but L1 returns the conditional median: with multiple valid grasp/place strategies it cannot represent them separately and may output a failing in-between action. The VLM + flow-matching expert produces continuous multimodal chunks, and Knowledge Insulation (stop_gradient) keeps the backbone's language understanding for instructions like 'the green tote, not the red one'; a compact backbone fits 24 GB, and asynchronous execution (action queue or RTC) keeps the 30 Hz stream smooth while the next chunk is computed.",
            },
            {
                "q": "A pillar, a latency spike and a human stepping left: three execution strategies",
                "outline": [
                    "Latency jumps to 180 ms at a 50 Hz loop (20 ms per tick): about 9 ticks pass before a new chunk is ready.",
                    "Synchronous open-loop chunks (K = H): the robot finishes its whole old chunk blind (possibly curving left, into the human), then stalls 180 ms - slow reaction, jerky motion.",
                    "ACT temporal ensembling needs a new chunk every tick - impossible at 180 ms; with w_i = e^(-lambda i) (i = 0 oldest), lambda = 0 averages old 'left' and new 'right' into 'straight' (into the pillar); lambda = 1.5 keeps going left, reacting slowly to the human.",
                    "RTC: keep executing the committed prefix (d = floor(180/20) = 9 actions) while computing the next chunk, then inpaint the new chunk to match that prefix - smooth switch to the right mode, no stall, no mode averaging.",
                    "RTC is best of the three, but a separate safety layer (speed/separation monitoring, CBF) must still stop for the human.",
                ],
                "answer": "At 50 Hz the controller needs an action every 20 ms; a 180 ms inference gap means nine ticks without new predictions. Synchronous chunking executes the whole old chunk blind - if it curves left around the pillar, the robot continues into the lane where the human stepped, then stalls. ACT ensembling averages all chunks' predictions for the current timestep with exponential weights; under 180 ms it cannot query every tick, and even if it could, averaging is dangerous with multimodal demos: equal weights turn left+right into straight (into the pillar), large lambda follows the old left plan and reacts slowly. Real-Time Chunking runs inference asynchronously: the robot keeps executing the committed prefix (d ~ 9 actions) while the new chunk is generated with inpainting that fixes those first actions, switching smoothly to the right-hand route without stalls or averaging. The human's safety must not depend on the policy - an independent safety function must slow or stop the robot.",
            },
            {
                "q": "Hospital VLA: wrong bottle with low entropy, stuck drawers; post-training strategy",
                "outline": [
                    "Failure 1 (wrong bottle, confident) is a grounding problem: low attention entropy does not mean correct. Fix with more demos containing distractors, VLM co-training / Knowledge Insulation, interactive corrections (DAgger), and an independent check (barcode/label OCR) before grasping. RL alone does not fix semantic confusion.",
                    "Failure 2 (stuck on stiff drawers, no recovery) is a robustness problem - suits RECAP (pi0.6*): deploy, collect autonomous rollouts plus human corrections, train a value function, label actions advantage-positive/negative, retrain with advantage conditioning, condition on 'positive' at test time.",
                    "Why PPO is hard on a flow head: no tractable log pi(a|o) (deterministic ODE), huge model, on-policy sample demands on real hardware, unsafe exploration in a hospital.",
                    "RECAP bypasses it: no likelihood ratio - supervised flow matching conditioned on an advantage indicator (offline-RL style), learning from all collected data including corrections.",
                    "Keep an independent safety envelope: geofencing, force limits, E-stop.",
                ],
                "answer": "The two failures have different causes. Grabbing the wrong look-alike bottle with low attention entropy is a grounding problem - entropy measures concentration, not correctness. It is a data problem: more demos with look-alike distractors, keep the VLM's language ability via co-training/Knowledge Insulation, collect corrections DAgger-style, and add a deterministic check such as scanning the label before grasping. Getting stuck on unfamiliar drawers shows imitation's limits: the 500 demos contain few failures/recoveries to imitate - this is where learning from experience helps. RECAP records autonomous attempts with sparse outcomes plus human corrections, trains a value function predicting progress, labels each action by its advantage (interventions positive), retrains conditioned on the advantage label, and at test time conditions on 'advantage positive', learning recovery strategies absent from the demos. PPO is impractical here: it needs exact action likelihoods a flow head does not provide cheaply, fresh on-policy rollouts on real hospital hardware, and free exploration near patients is unacceptable. RECAP uses the same supervised flow-matching objective as pretraining, conditioned on advantage, learning offline. Throughout, keep an independent safety envelope: workspace limits, force/speed clamps, E-stop.",
            },
        ],
        "mcq": [
            {
                "q": "Which equation is ACT temporal ensembling?",
                "options": [
                    r"a_t = \frac{\sum_i w_i \tilde a_i}{\sum_i w_i},\quad w_i = e^{-\lambda i},\ i = 0 \text{ oldest}",
                    r"d = \lfloor \delta / \Delta t \rfloor,\ e.g.\ \lfloor 180\,\mathrm{ms} / 20\,\mathrm{ms} \rfloor = 9",
                    r"H = -\sum_j p_j \ln p_j",
                    r"\mathrm{softmax}\Big(\frac{q \cdot k_j}{\sqrt{d}}\Big)",
                ],
                "latex": True,
                "answer": 0,
                "why": "Larger lambda weights older chunks more (smoother, slower reaction) and can average incompatible modes.",
            },
            {
                "q": "For bimanual kitting at 30 Hz on a 24 GB GPU, the best architecture is",
                "options": [
                    "Autoregressive discrete tokens (OpenVLA ~1-6 Hz, pi0-FAST ~1.3 chunks/s - too slow, quantised)",
                    "Parallel L1 regression (OFT) - fast but predicts the median, not multimodal",
                    "VLM + flow-matching action expert with Knowledge Insulation (pi0.5/SmolVLA-style), with chunking + RTC for 30 Hz",
                    "MSE BC",
                ],
                "answer": 2,
                "why": "Continuous multimodal chunks + preserved language grounding + compact backbone fitting 24 GB; benchmark end-to-end latency.",
            },
            {
                "q": "At 50 Hz with a 180 ms latency spike (9 ticks), the best execution strategy is",
                "options": [
                    "Synchronous open-loop chunk (finishes the old chunk blind, then stalls)",
                    "ACT ensembling with lambda = 0 (averages old left + new right into straight, into the pillar)",
                    "RTC: execute the committed prefix (d = 9) while inpainting the new chunk to match it",
                    "Stop the robot for 180 ms",
                ],
                "answer": 2,
                "why": "RTC gives a smooth switch without stalls or mode averaging; a separate safety layer must still handle the human.",
            },
            {
                "q": "A hospital VLA confidently grabs the wrong look-alike bottle (low attention entropy). The correct interpretation and fix:",
                "options": [
                    "Low entropy means it is safe",
                    "Low entropy means concentrated, not correct - a grounding problem: add distractor demos, VLM co-training/KI, DAgger corrections, and an independent check like label OCR",
                    "Retrain with PPO on the robot",
                    "Increase the temperature",
                ],
                "answer": 1,
                "why": "Entropy measures concentration, not correctness. For stuck drawers (robustness), RECAP advantage-conditioned post-training is the fit.",
            },
        ],
    },
]
