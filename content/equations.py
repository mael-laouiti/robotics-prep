"""Recognizable equations from the ITI8800 equation recognition sheet (LaTeX)."""

BAYES_RULE = r"p(x \mid y) = \frac{p(y \mid x)\, p(x)}{p(y)}"

BAYES_FILTER = r"""
\overline{bel}(x_t) = \int p(x_t \mid u_t, x_{t-1})\, bel(x_{t-1})\, dx_{t-1}
\qquad
bel(x_t) = \eta\, p(z_t \mid x_t)\, \overline{bel}(x_t)
"""

KALMAN = r"""
\bar{\mu}_t = A_t\mu_{t-1} + B_t u_t
\qquad
\bar{\Sigma}_t = A_t\Sigma_{t-1}A_t^\top + R_t
"""

KALMAN_GAIN = r"""
K_t = \bar{\Sigma}_t C_t^\top (C_t\bar{\Sigma}_t C_t^\top + Q_t)^{-1}
\qquad
\mu_t = \bar{\mu}_t + K_t(z_t - C_t\bar{\mu}_t)
\qquad
\Sigma_t = (I - K_t C_t)\bar{\Sigma}_t
"""

LOG_ODDS = r"""
l_{t,i} = l_{t-1,i} + \log\frac{p(m_i \mid z_t, x_t)}{1 - p(m_i \mid z_t, x_t)} - l_0
"""

SLAM_ONLINE_VS_FULL = r"""
p(x_t, m \mid z_{1:t}, u_{1:t})
\qquad \text{vs} \qquad
p(x_{1:t}, m \mid z_{1:t}, u_{1:t})
"""

JACOBIAN = r"\dot{x} = J(\theta)\,\dot{\theta}"

PID = r"u(t) = K_p e(t) + K_i \int_0^t e(\tau)\, d\tau + K_d \frac{de(t)}{dt}"

PPO_CLIP = r"""
L^{CLIP}(\theta) = \mathbb{E}_t\left[\min\big(r_t(\theta)\hat A_t,\;
\mathrm{clip}(r_t(\theta), 1-\epsilon, 1+\epsilon)\hat A_t\big)\right]
"""

GAE = r"""
\delta_t = r_t + \gamma V(s_{t+1}) - V(s_t)
\qquad
\hat A_t = \delta_t + \gamma\lambda \hat A_{t+1}
"""

SAC_ENTROPY = r"""
J(\pi) = \sum_t \mathbb{E}\left[r(s_t, a_t) + \alpha\, \mathcal{H}(\pi(\cdot \mid s_t))\right]
"""

BC_LOSS = r"""
\min_\theta \frac{1}{N}\sum_i \lVert \hat\pi_\theta(s_i) - a_i^* \rVert^2
\qquad
\text{BC: } O(\epsilon T^2) \quad \text{DAgger: } O(\epsilon T)
"""

CBF_CONDITION = r"\dot h(x, u) \ge -\alpha\, h(x) \qquad \text{e.g. } h(x) = x - d"

CBF_QP = r"""
u^* = \arg\min_u \lVert u - u_{nom} \rVert^2
\quad \text{s.t.} \quad
L_f h(x) + L_g h(x)\,u \ge -\alpha\, h(x)
"""

CN_CBF = r"""
h_\Theta(z) = \ell(z) - r_\Theta(z),\; r_\Theta \ge 0
\qquad
\ell(z) = \sqrt{x_{rel}^2 + y_{rel}^2} - R_{min}
"""

NERF_RENDER = r"""
\alpha_i = 1 - e^{-\sigma_i \delta_i}
\qquad
T_i = \prod_{j<i}(1 - \alpha_j)
\qquad
w_i = T_i\alpha_i
"""

NERF_OUTPUTS = r"""
\hat C(r) = \sum_i w_i c_i
\qquad
\hat D(r) = \sum_i w_i t_i
\qquad
\hat O(r) = \sum_i w_i
"""

POSITIONAL_ENCODING = r"""
\gamma(p) = \big(\sin(2^0\pi p), \cos(2^0\pi p), \ldots,
\sin(2^{L-1}\pi p), \cos(2^{L-1}\pi p)\big)
"""

GAUSS_3DGS = r"\Sigma = R S S^\top R^\top"

DIFFUSION = r"""
A^k = \sqrt{\bar\alpha_k}\, A^0 + \sqrt{1 - \bar\alpha_k}\,\epsilon
\qquad
\mathcal{L} = \mathbb{E}\,\lVert \epsilon - \epsilon_\theta(A^k, O_t, k)\rVert^2
"""

FLOW_MATCHING = r"""
x_\tau = (1-\tau)x_0 + \tau A
\qquad
\mathcal{L} = \mathbb{E}\,\lVert v_\theta(x_\tau, O_t, \tau) - (A - x_0) \rVert^2
\qquad
x_{\tau+\Delta} = x_\tau + \Delta\, v_\theta
"""

ACT_ENSEMBLING = r"""
a_t = \frac{\sum_i w_i\, \tilde a_i}{\sum_i w_i},
\qquad
w_i = e^{-\lambda i}
"""

ATTENTION_ENTROPY = r"""
\mathrm{softmax}\Big(\frac{q \cdot k_j}{\sqrt{d}}\Big)
\qquad
H = -\sum_j p_j \ln p_j
"""

RTC_DELAY = r"d = \lfloor \delta / \Delta t \rfloor \qquad \text{e.g. } \lfloor 180\,\mathrm{ms} / 20\,\mathrm{ms} \rfloor = 9"
