"""Seminars 5-8 content."""
from . import equations as eq

SEMINARS_5_8 = [
    {
        "id": "S5",
        "kind": "seminar",
        "title": "Localization: EKF, grid localization, MCL, kidnapped robot",
        "takeaways": [
            "Localization problems: position tracking (known start), global localization (unknown start), kidnapped robot (teleported). Also static vs dynamic environments, passive vs active, single vs multi-robot.",
            "EKF localization cannot relocalise after a kidnap. MCL (particle filter) can, if it resamples and injects random particles.",
            "Classical 2D filters are the basis of modern LiDAR-inertial odometry (FAST-LIO, Point-LIO use an iterated error-state Kalman filter) and learned visual odometry.",
        ],
        "equations": [eq.KALMAN, eq.KALMAN_GAIN],
        "lab": {
            "id": "EX05",
            "what": "EKF localization: velocity motion model with Jacobians, range-bearing correction to known landmarks, angle normalisation.",
            "why": "Gaussian state estimation for nonlinear robots.",
            "where": "Mobile robot localization, sensor fusion.",
        },
        "ap": [
            {
                "q": "EKF with unknown correspondences in a symmetric landmark map",
                "outline": [
                    "With unknown correspondences the EKF picks the most likely landmark (maximum likelihood); in a symmetric map several landmarks predict nearly the same measurement.",
                    "A wrong association gives a confident update toward the wrong place; covariance shrinks even though the estimate is wrong - overconfident and inconsistent.",
                    "The unimodal Gaussian cannot keep the alternative hypothesis, so the error locks in; later correct measurements look like outliers and get rejected - divergence.",
                    "Fixes: gating with Mahalanobis distance, multi-hypothesis tracking, joint compatibility tests, delayed decisions, distinctive landmarks, or a particle filter / MCL.",
                ],
                "answer": "Without labels the filter must decide which landmark a reading belongs to, usually the one whose predicted measurement is most likely. In a symmetric environment several landmarks are equally plausible; committing to the wrong one pulls the estimate to a wrong pose while the Kalman update shrinks the covariance - the filter is now confidently wrong. The single Gaussian peak means the correct hypothesis is gone; later correct associations produce large innovations that gating may reject, and the error persists or grows. Robust alternatives keep multiple hypotheses: multi-hypothesis EKF explicitly, particle filters implicitly.",
            },
            {
                "q": "Grid localization: cell size vs localization error",
                "outline": [
                    "Smaller cells mean less discretization error and better accuracy, but the number of cells grows with x * y * theta (cubic), so memory and update time explode.",
                    "Larger cells are cheap but coarse; the pose is only known to the cell centre and one cell can contain very different expected measurements, so the sensor model must be blurred and information is lost.",
                    "Lasers are precise, so their error keeps falling with smaller cells; sonar is noisy, so the gain levels off sooner.",
                    "Pick the coarsest resolution that meets the accuracy need, or use variable resolution, or switch to MCL which focuses computation where the probability mass is.",
                ],
                "answer": "Grid localization is a histogram filter over (x, y, theta); each cell holds the probability the robot is there, and the represented pose is the cell's centre of mass, so accuracy is capped at about half a cell. Halving the cell size in all three dimensions multiplies the cell count by 8 and every update touches all cells. Coarse cells also force a smoothed sensor model that discards the laser's precision. The trade-off is accuracy vs memory/compute; in practice choose a real-time resolution or move to MCL, which adapts density to where the robot probably is.",
            },
            {
                "q": "Why standard MCL fails after a kidnap or particle deprivation",
                "outline": [
                    "After convergence all particles cluster around the believed pose; resampling only copies existing particles, so none is near the new true pose.",
                    "Every particle explains the measurements badly, but normalisation still makes weights sum to 1 - the filter keeps choosing the best of the bad particles.",
                    "Particle deprivation: with finite M and repeated resampling, sensor noise can wipe out all particles near the truth - the same dead end.",
                    "Fix: inject random particles (augmented MCL injects more when short-term likelihood drops below long-term likelihood, w_fast vs w_slow), sensor resetting, more particles, or resample only when the effective sample size is low.",
                    "PA01 test: the filter converges at pose A, the robot is moved to B, and after 50 rounds the estimate is still more than 5 m wrong.",
                ],
                "answer": "MCL reweights and resamples M samples; resampling cannot create particles in empty regions, so after a teleport the true pose lies where there are no particles and the filter has no matching hypothesis. Weights are still normalised, so it does not notice all hypotheses are poor. The same happens via deprivation without a kidnap. Remedies: inject a small fraction of uniformly random particles (adaptively in augmented MCL via w_fast/w_slow), sensor resetting, low-variance/adaptive resampling, larger M.",
            },
        ],
        "mcq": [
            {
                "q": "Which equation is the Kalman gain and correction step?",
                "options": [
                    r"K_t = \bar{\Sigma}_t C_t^\top (C_t \bar{\Sigma}_t C_t^\top + Q_t)^{-1},\quad \mu_t = \bar{\mu}_t + K_t(z_t - C_t \bar{\mu}_t)",
                    r"p(x \mid y) = \frac{p(y \mid x)\, p(x)}{p(y)}",
                    r"l_{t,i} = l_{t-1,i} + \log\frac{p}{1-p} - l_0",
                    r"a_t = \frac{\sum_i w_i \tilde a_i}{\sum_i w_i},\quad w_i = e^{-\lambda i}",
                ],
                "latex": True,
                "answer": 0,
                "why": "K = Sigma C^T (C Sigma C^T + Q)^-1, then correct the mean with the innovation z - C mu_bar and shrink the covariance.",
            },
            {
                "q": "In a symmetric landmark map with unknown correspondences, the EKF commits to the wrong landmark. What happens?",
                "options": [
                    "Nothing, the next measurement fixes it",
                    "Covariance shrinks while the estimate is wrong (overconfident/inconsistent), the alternative hypothesis is lost, later correct measurements are rejected as outliers - divergence",
                    "The filter switches to a particle filter automatically",
                    "The map is deleted",
                ],
                "answer": 1,
                "why": "A unimodal Gaussian cannot keep the alternative; a wrong association locks in and the filter becomes confidently wrong. Fixes: gating, multi-hypothesis tracking, MCL.",
            },
            {
                "q": "Halving the cell size in x, y and theta of a grid localizer multiplies the number of cells by:",
                "options": ["2", "4", "8", "16"],
                "answer": 2,
                "why": "Cells grow with x * y * theta - cubic. Halving each dimension gives 2^3 = 8x the cells, and every update touches all of them.",
            },
            {
                "q": "After a kidnap, standard MCL keeps failing because:",
                "options": [
                    "The map is corrupted",
                    "Resampling only copies existing particles, so no particle exists near the new true pose and weights still sum to 1",
                    "The GPS is broken",
                    "Too many particles slow it down",
                ],
                "answer": 1,
                "why": "Fix: inject random particles (augmented MCL uses w_fast < w_slow as the kidnap signal), sensor resetting, or adaptive resampling.",
            },
        ],
    },
    {
        "id": "S6",
        "kind": "seminar",
        "title": "Mapping and point clouds: occupancy grids, OctoMap, registration",
        "takeaways": [
            "Occupancy grid mapping with known poses: each cell is a binary variable updated independently in log-odds form: l_t = l_(t-1) + inverse sensor model - l_0. Additive updates are cheap and numerically stable.",
            "Inverse sensor model: cells along the beam become more likely free, the cell at the hit more likely occupied.",
            "Point cloud: unordered set of multidimensional points (XYZ plus colour, intensity, reflectance, radial velocity). ROS type PointCloud2. Libraries: Open3D, PCL.",
            "OctoMap: probabilistic 3D occupancy in an octree, multi-resolution, memory-efficient. WaveMap: wavelets for multi-resolution volumetric mapping.",
            "Registration: RANSAC (global, robust to outliers), ICP (local refinement, needs a good initial guess), NDT (Gaussians per cell, smooth optimisation), MAGSAC++ (marginalises over the noise scale).",
        ],
        "equations": [eq.LOG_ODDS],
        "lab": {
            "id": "EX06",
            "what": "Point-cloud perception: 2D NDT grid (mean + covariance per cell), robust line fitting with simplified MAGSAC++, mocked PTv3 semantic labels.",
            "why": "Structured vs unstructured representation; robust estimation without a fixed inlier threshold.",
            "where": "Scan registration, wall and plane extraction, semantic mapping.",
        },
        "ap": [
            {
                "q": "A moving person in an occupancy grid map",
                "outline": [
                    "Standard mapping assumes a static world; each cell's log-odds update is additive: l_t = l_(t-1) + log-odds(inverse model) - l_0.",
                    "While the person is seen, cells on their path gain occupied evidence; after they leave, beams pass through and slowly cancel it - until then the map holds 'ghost' obstacles the planner treats as real.",
                    "A long-observed cell has a very large log-odds, so it takes equally long to change; without clamping the map adapts slowly.",
                    "Mitigations: clamp log-odds (as OctoMap does), add decay over time, detect and filter dynamic objects before mapping, or use explicitly dynamic map models.",
                ],
                "answer": "Occupancy mapping computes p(m_i | z_1:t, x_1:t) assuming the world does not change. A moving person violates this: cells they occupy get occupied evidence; once they move on, later beams add free evidence that cancels it over time. A person who stood still leaves a strong trace needing many free readings to erase, and meanwhile the planner sees phantom obstacles along their trajectory. Long-observed free corridors resist showing a person standing in them. Practically: clamp log-odds to a bounded range, decay old evidence, or remove dynamic objects with tracking/semantic segmentation before updating the map.",
            },
            {
                "q": "Why turn raw point clouds into OctoMap or WaveMap?",
                "outline": [
                    "Memory: raw clouds grow without bound; octrees merge/prune uniform regions and wavelets compress, so memory stays bounded.",
                    "Free and unknown space: a raw cloud only stores hits; a volumetric map separates occupied, free and unknown - which planning and exploration need.",
                    "Noise and fusion: probabilistic (log-odds) updates average many noisy scans into one consistent estimate.",
                    "Fast multi-resolution queries: coarse levels for global planning, fine levels for collision checks near the robot.",
                    "Cost: discretisation error, lost per-point attributes (unless stored per voxel), update computation.",
                ],
                "answer": "A modern LiDAR produces hundreds of thousands of points per second, and a raw cloud cannot answer the robot's questions: is this space free, have I seen it, can I move here? Hierarchical volumetric maps solve this. OctoMap stores occupancy probabilities in an octree - uniform regions become single coarse nodes - and each update is probabilistic, fusing noisy scans with clamping for adaptation. Unseen space stays 'unknown' rather than empty, so planners do not drive into unobserved areas. Queries work at any tree depth: coarse for global planning, fine for local collision checks. WaveMap gets similar benefits via wavelets. The trade-off: information below voxel size and per-point attributes are lost unless kept explicitly.",
            },
            {
                "q": "How NDT differs from ICP",
                "outline": [
                    "ICP matches each point to its nearest neighbour, solves the transform, repeats; it needs a good initial guess because nearest-neighbour matches are wrong when scans are far apart - local minima.",
                    "NDT splits the reference scan into cells and fits a normal distribution (mean + covariance) to each cell; the scan becomes a piecewise smooth probability density.",
                    "Registration maximises the summed density of the transformed new points - no explicit correspondences; the score is smooth and differentiable, so Newton's method works.",
                    "Faster, more robust to noise, wider basin of convergence (wider still with multi-resolution cells). Still local: cell size matters and a very bad initial guess can still fail.",
                ],
                "answer": "ICP alternates correspondence-finding (closest points) with transform solving; poor initial alignment makes closest points wrong matches, converging to local minima, and nearest-neighbour search is expensive. NDT replaces discrete points with a continuous model: per-cell Gaussians capturing whether a surface is a point, line or plane. It maximises the summed Gaussian density of the transformed points - smooth, with analytic gradients/Hessians for Newton optimisation, no correspondence search. Gaussians spread each point's influence over a cell, widening the convergence basin and averaging noise. NDT still needs a reasonable initial guess and tuned cell size.",
            },
        ],
        "mcq": [
            {
                "q": "Which equation is the occupancy grid log-odds update?",
                "options": [
                    r"l_{t,i} = l_{t-1,i} + \log\frac{p(m_i \mid z_t, x_t)}{1 - p(m_i \mid z_t, x_t)} - l_0",
                    r"\dot{x} = J(\theta)\,\dot{\theta}",
                    r"K_t = \bar{\Sigma}_t C_t^\top (C_t \bar{\Sigma}_t C_t^\top + Q_t)^{-1}",
                    r"\alpha_i = 1 - e^{-\sigma_i \delta_i}",
                ],
                "latex": True,
                "answer": 0,
                "why": "Each cell updates additively in log-odds form with the inverse sensor model, minus the prior l_0. Cheap and numerically stable.",
            },
            {
                "q": "ICP vs NDT: which statement is true?",
                "options": [
                    "ICP needs no initial guess; NDT is slower",
                    "ICP matches nearest neighbours and can get stuck in local minima without a good initial guess; NDT fits Gaussians per cell and optimises a smooth score with a wider convergence basin",
                    "NDT requires exact correspondences",
                    "ICP is globally optimal",
                ],
                "answer": 1,
                "why": "NDT models each cell as a Gaussian and maximises density - smooth, differentiable, no correspondences, wider basin. Both are still local methods.",
            },
            {
                "q": "A person walks through a room mapped with an occupancy grid. The likely artifact is:",
                "options": [
                    "The map becomes more accurate",
                    "Ghost obstacles along the person's path until enough free observations cancel the occupied evidence",
                    "The map is deleted",
                    "Nothing, cells are independent of time",
                ],
                "answer": 1,
                "why": "Static-world assumption violated: occupied evidence lingers until free beams cancel it; clamping log-odds (OctoMap) speeds adaptation.",
            },
            {
                "q": "Why convert raw point clouds to OctoMap/WaveMap? Choose the best reason:",
                "options": [
                    "To get bounded memory plus explicit free/occupied/unknown space for planning, with probabilistic fusion of noisy scans",
                    "To increase the number of points",
                    "Because raw clouds cannot be visualised",
                    "To remove all noise permanently",
                ],
                "answer": 0,
                "why": "Octrees/wavelets compress, volumetric maps separate occupied/free/unknown, and log-odds updates fuse scans probabilistically; multi-resolution queries serve global and local planning.",
            },
        ],
    },
    {
        "id": "S7",
        "kind": "seminar",
        "title": "SLAM: online vs full, loop closure, front-end/back-end",
        "takeaways": [
            "SLAM = localization + mapping at the same time; its defining feature is loop closure.",
            "Online SLAM estimates the current pose + map (filtering). Full SLAM estimates the whole path + map (smoothing / optimisation).",
            "Front-end (sensor-dependent): features, tracking, loop-closure detection. Back-end (sensor-independent): MAP estimation and pose-graph optimisation.",
            "In EKF SLAM landmarks are correlated; uncertainty grows while exploring and a loop closure shrinks it across the whole map.",
            "Modern systems: ORB-SLAM3, RTAB-Map, Cartographer, LIO-SAM, KISS-SLAM, DROID-SLAM.",
        ],
        "equations": [eq.SLAM_ONLINE_VS_FULL],
        "lab": {
            "id": "EX07",
            "what": "Pose-graph SLAM back-end: open-loop odometry, front-end geometric verification of a loop closure, graph error, Gauss-Newton relaxation (H*dx = -b).",
            "why": "Shows drift and how a loop closure redistributes it; demonstrates the front-end/back-end split.",
            "where": "Graph SLAM (g2o, GTSAM, Cartographer).",
        },
        "ap": [
            {
                "q": "Online vs full SLAM, and front-end vs back-end",
                "outline": [
                    "Online SLAM estimates p(x_t, m | z_1:t, u_1:t): current pose + map, past poses integrated out - a recursive filter (EKF SLAM).",
                    "Full SLAM estimates p(x_1:t, m | z_1:t, u_1:t): the whole trajectory + map - smoothing/optimisation over all constraints (graph SLAM, factor graphs); past poses can be corrected and relinearised at loop closure.",
                    "Front-end (sensor-specific): feature extraction, odometry, data association, loop-closure detection; turns raw data into constraints (edges with measurements and information matrices).",
                    "Back-end (sensor-independent): solves the pose graph by least squares (Gauss-Newton, Levenberg-Marquardt, g2o, GTSAM); swapping LiDAR for a camera means replacing only the front-end.",
                ],
                "answer": "Online SLAM keeps only the latest pose and map, marginalising out the past - cheap per step but earlier linearisation decisions are frozen. Full SLAM keeps the entire trajectory as variables; every odometry reading and observation is a constraint in a graph, and the estimate minimises the total weighted error. A loop closure redistributes accumulated drift along the whole trajectory, which a filter cannot do as cleanly. The front-end knows the sensor (features, relative motion, place recognition) and outputs edges; the back-end only sees the graph, which is why it is sensor-independent and modular. EX07 built exactly this: open-loop odometry, geometric loop-closure verification in the front-end, Gauss-Newton relaxation in the back-end.",
            },
            {
                "q": "Why all ellipses shrink at loop closure, and the effect of a false association",
                "outline": [
                    "In EKF SLAM the robot pose and all landmarks share one joint covariance matrix; landmarks are correlated because each was measured from a robot pose with the same accumulated error.",
                    "Re-observing an early, well-known landmark sharply reduces the robot's pose uncertainty; the off-diagonal correlation terms carry this correction to every linked landmark and pose, so all ellipses shrink at once.",
                    "False positive association: the filter applies a confident but wrong correction; the map warps, covariance shrinks wrongly (overconfident, inconsistent), and the EKF cannot undo it - possible divergence.",
                    "Mitigations: gating, geometric verification of loop closures, robust kernels and switchable constraints in graph SLAM.",
                ],
                "answer": "Each new landmark is initialised from the current pose, which already carries drift, so pose and landmark estimates are correlated in the joint covariance. Re-observing an early landmark (low uncertainty when mapped) tightly constrains the current pose, and the Kalman gain propagates this through the correlation terms to every other landmark - the whole map snaps into place. The same mechanism makes errors catastrophic: a wrong loop-closure match applies a strong wrong correction to the whole map and shrinks the covariance as if real information was gained; the EKF keeps no history to undo it. Graph systems are more forgiving: bad edges can be down-weighted with robust kernels or switchable constraints after geometric verification (as EX07's front-end did).",
            },
            {
                "q": "Why standard EKF SLAM is rarely used for large maps",
                "outline": [
                    "Space: the covariance matrix is (3 + 2N) x (3 + 2N) in 2D - O(N^2) memory.",
                    "Time: each measurement update touches the whole covariance - O(N^2) per update; thousands of landmarks cannot run in real time.",
                    "Accuracy: linearisation errors accumulate and past linearisation points cannot be revisited, so large loops make the filter inconsistent.",
                    "Robustness: single-hypothesis data association - one wrong match can ruin the map. Needs point landmarks while modern systems use dense scans or many features.",
                    "Modern alternative: sparse graph optimisation (g2o, GTSAM, iSAM2) with keyframes, sliding windows and submaps.",
                ],
                "answer": "EKF SLAM's state grows linearly with landmark count N but the covariance grows quadratically and every update modifies all of it, so building- or city-scale maps are infeasible. Quality also degrades: linearisation errors accumulate and cannot be revisited, hard data-association decisions cannot be revised. Full-SLAM back-ends avoid this because the pose-graph information matrix is sparse (each pose connects only to neighbours and loop closures), so sparse solvers scale to very large problems and can relinearise and reject bad constraints. That is why ORB-SLAM3, Cartographer and LIO-SAM use graph optimisation, usually with a filter or odometry front-end.",
            },
        ],
        "mcq": [
            {
                "q": "Which pair distinguishes online SLAM from full SLAM?",
                "options": [
                    r"p(x_t, m \mid z_{1:t}, u_{1:t}) \ \text{vs}\ p(x_{1:t}, m \mid z_{1:t}, u_{1:t})",
                    r"p(x \mid y) = \frac{p(y \mid x)\, p(x)}{p(y)}",
                    r"l_{t,i} = l_{t-1,i} + \log\frac{p}{1-p} - l_0",
                    r"\dot{x} = J(\theta)\,\dot{\theta}",
                ],
                "latex": True,
                "answer": 0,
                "why": "Online SLAM: current pose + map only (filtering). Full SLAM: whole path + map (smoothing/optimisation over all constraints).",
            },
            {
                "q": "Why do all landmark uncertainty ellipses shrink at once at a loop closure in EKF SLAM?",
                "options": [
                    "Each landmark is re-initialised",
                    "Pose and landmarks share one joint covariance; correlations carry the correction from the re-observed landmark to every linked landmark and pose",
                    "The map is reset",
                    "The sensor gets more accurate",
                ],
                "answer": 1,
                "why": "Off-diagonal covariance terms propagate the loop-closure information across the whole map. A false association does the opposite: confident, wrong, irreversible.",
            },
            {
                "q": "Why is EKF SLAM rarely used for large maps?",
                "options": [
                    "It needs too few landmarks",
                    "The joint covariance is O(N^2) in memory and every update is O(N^2) in time",
                    "It cannot handle loop closures",
                    "It only works with cameras",
                ],
                "answer": 1,
                "why": "Modern systems use sparse graph optimisation (g2o, GTSAM, iSAM2) with keyframes and submaps instead.",
            },
            {
                "q": "In a SLAM system, which component is sensor-independent and only solves constraints?",
                "options": ["The front-end", "The back-end", "The URDF", "The launch file"],
                "answer": 1,
                "why": "The back-end solves the pose graph by least squares; swapping LiDAR for a camera means replacing only the front-end.",
            },
        ],
    },
    {
        "id": "S8",
        "kind": "seminar",
        "title": "Motion planning: C-space, A*, RRT/RRT*/PRM, behavior trees",
        "takeaways": [
            "Motion planning: find controls u(t) taking the robot from x_start to x_goal while staying in free configuration space C_free. Path planning is the purely geometric subproblem.",
            "Problem types: fewer controls than DoF (m < n, a car: non-holonomic), online vs offline, optimal vs satisficing, exact vs approximate.",
            "Planner properties: single vs multiple query, anytime, complete / resolution complete / probabilistically complete.",
            "Methods: complete (low-DoF only), grid (A*), sampling (RRT, RRT*, PRM), potential fields, nonlinear optimisation, smoothing.",
            "Obstacle inflation grows obstacles by the robot radius (Minkowski sum) so the robot is a point in C-space. RRT* adds ChooseParent + Rewire (asymptotically optimal). PRM builds a reusable roadmap. BehaviorTree.CPP integrates with ROS 2 (Nav2). OMPL separates state space, validity checker, planner and goal.",
        ],
        "equations": [],
        "lab": {
            "id": "EX08",
            "what": "RRT path planner with circular obstacles, goal biasing, step-limited steering, collision checks, then path smoothing (shortcutting).",
            "why": "Sampling-based planning in continuous space; raw RRT paths are jagged.",
            "where": "Mobile robot and manipulator planning (OMPL).",
        },
        "ap": [
            {
                "q": "Obstacle inflation, and grid A* for a non-holonomic robot",
                "outline": [
                    "Inflation grows every obstacle by the robot's radius (Minkowski sum); the robot becomes a point in C-space, so a collision check is 'is this cell free?'.",
                    "Cost: conservative - narrow passages close when inflated obstacles overlap; for non-circular robots the shape depends on orientation (exact only for a disc robot).",
                    "Grid A* is optimal and resolution complete on the grid and simple, but assumes the robot can move to any neighbouring cell.",
                    "For a car (m < n: forward speed + steering for x, y, theta), grid paths with sharp corners or sideways moves are not executable because of the minimum turning radius.",
                    "Fixes: hybrid A* or state lattices over (x, y, theta) with motion primitives (bigger search space), or smoothing + a local controller.",
                ],
                "answer": "Planning in C-space checks whether the whole robot body collides, which is expensive. For a roughly circular robot, expanding obstacles by the radius lets the robot be treated as a point: a cell is reachable by the centre or not. The downside is conservatism: obstacles closer than the robot's diameter merge, closing tight real passages, and one inflation radius is unsafe or overly conservative for elongated robots. A* on that grid finds the shortest grid path but implicitly allows 4/8-direction moves; a car cannot move sideways and has a minimum turning radius, so corner-heavy paths are not executable. Hybrid A*/lattice planners add heading theta and feasible motion primitives at the cost of a bigger state space; optimality then holds only with respect to the discretisation.",
            },
            {
                "q": "RRT vs RRT* vs PRM, and when to choose PRM",
                "outline": [
                    "RRT: single-query tree grown from the start, fast, low overhead, probabilistically complete, but paths are jagged and not optimal.",
                    "RRT*: adds ChooseParent + Rewire over a neighbourhood; asymptotically optimal but more computation per sample.",
                    "PRM: multi-query - builds a roadmap of free samples connected to nearest neighbours once (expensive), then each query is a cheap graph search.",
                    "Choose PRM when the environment is static and many queries are planned in it (fixed workcell, repeated pick-and-place, warehouse layout). Avoid PRM in changing environments (stale roadmap) or for one-off queries.",
                    "All three struggle with narrow passages.",
                ],
                "answer": "RRT samples a random configuration, finds the nearest tree node and steps toward it, biasing exploration so it finds feasible paths quickly even in high dimensions, but the first path is long and jagged (EX08 smooths it). RRT* chooses the parent among nearby nodes with the lowest cost-to-come and rewires neighbours through the new node, converging to the optimal path with more samples - an anytime planner, at higher per-iteration cost. PRM splits learning from query: an expensive roadmap is built once and each query is a fast graph search, so it wins for static environments with many queries (industrial arm in a fixed cell) and loses when the environment changes or only one path is needed.",
            },
            {
                "q": "Why behavior trees beat FSMs, and how a BT node calls OMPL",
                "outline": [
                    "FSMs need explicit transitions between states, growing roughly quadratically with states; adding a behaviour means editing many transitions; logic is hard to reuse or read.",
                    "BTs compose small nodes (Sequence, Fallback, Decorators, Conditions, Actions); subtrees are reusable modules; the tree is ticked repeatedly so it reacts every tick.",
                    "Fallbacks give clean failure handling (door: open -> unlock -> smash, then enter); trees are readable, debuggable, visualisable and integrate with ROS 2 (Nav2, BehaviorTree.CPP).",
                    "OMPL interface: an asynchronous Action node sends a planning request (start/goal from the blackboard) to a planner (e.g. a ROS 2 action server wrapping OMPL) and returns RUNNING; on completion it writes the path to the blackboard and returns SUCCESS; on timeout/no solution FAILURE, so a Fallback can run recovery. Halting cancels the request.",
                ],
                "answer": "An FSM models behaviour as states with explicit transitions; real robot behaviour has many states and exceptions, so the machine becomes an unmaintainable tangle. A behavior tree organises the same logic hierarchically: Conditions and Actions as leaves, Sequence/Fallback as control nodes. Each tick starts at the root, so conditions are re-evaluated continuously and the tree reacts without explicit transitions; subtrees encapsulate reusable skills. For planning, the BT wraps OMPL in an asynchronous action node: request on first tick, RUNNING while planning (so higher-priority branches like an emergency stop can still preempt), path to the blackboard + SUCCESS on completion, FAILURE on timeout so a Fallback triggers recovery - keeping deliberation (BT) separate from the low-level planner, matching OMPL's modular design.",
            },
        ],
        "mcq": [
            {
                "q": "When should you choose PRM over RRT/RRT*?",
                "options": [
                    "For a one-off query in a changing environment",
                    "When the environment is static and many queries are planned in it (fixed workcell, repeated pick-and-place)",
                    "When you need asymptotic optimality",
                    "For narrow passages",
                ],
                "answer": 1,
                "why": "PRM's roadmap is expensive to build but each query is a cheap graph search - ideal for static multi-query environments; RRT/RRT* suit one-off or changing environments.",
            },
            {
                "q": "RRT* differs from RRT mainly by:",
                "options": [
                    "Growing multiple trees",
                    "ChooseParent (lowest cost-to-come among near nodes) + Rewire, making it asymptotically optimal",
                    "Ignoring obstacles",
                    "Being a grid method",
                ],
                "answer": 1,
                "why": "ChooseParent + Rewire give asymptotic optimality at higher per-sample compute; RRT itself is only probabilistically complete with jagged paths.",
            },
            {
                "q": "Why can't a plain grid A* path be executed by a car-like robot?",
                "options": [
                    "The grid is too small",
                    "Grid paths assume moves to any neighbour (including sideways and sharp corners); a car is non-holonomic with a minimum turning radius - use hybrid A*/lattices over (x, y, theta)",
                    "Cars cannot read grids",
                    "A* is not optimal",
                ],
                "answer": 1,
                "why": "m < n (fewer controls than DoF): the car cannot move sideways and cannot follow 45/90-degree corners. Hybrid A* adds heading and motion primitives.",
            },
            {
                "q": "Obstacle inflation (growing obstacles by the robot radius) makes the robot a point in C-space. Its main cost is:",
                "options": [
                    "It speeds up collision checking but closes narrow passages when inflated obstacles overlap, and is exact only for a disc robot",
                    "It removes all obstacles",
                    "It makes the robot bigger",
                    "Nothing, it is always safe",
                ],
                "answer": 0,
                "why": "Inflation is conservative: tight real passages disappear (Minkowski sum), and for elongated robots one radius is unsafe or overly conservative.",
            },
            {
                "q": "Why do behavior trees beat FSMs for complex robot behaviour?",
                "options": [
                    "FSMs have no states",
                    "BTs compose reusable subtrees and re-check conditions every tick; FSM transitions grow roughly quadratically and are hard to maintain",
                    "BTs are faster to execute",
                    "FSMs cannot fail",
                ],
                "answer": 1,
                "why": "Each tick re-evaluates conditions from the root (reactive), Fallbacks handle failure cleanly, and subtrees are modular - vs an FSM transition tangle.",
            },
        ],
    },
]
