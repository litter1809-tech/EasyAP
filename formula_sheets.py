"""Official AP Exam Equations & Formulas sheets, keyed by EasyAP course slug."""

from __future__ import annotations

FORMULA_SHEETS: dict[str, str] = {
    "ap-physics-1": r"""
**Constants & Conversions**
- $g = 9.8\text{ m/s}^2 \approx 10\text{ m/s}^2$
- $G = 6.67 \times 10^{-11}\text{ m}^3/(\text{kg}\cdot\text{s}^2)$

**Kinematics**
- $v_x = v_{x0} + a_x t$
- $x = x_0 + v_{x0} t + \frac{1}{2} a_x t^2$
- $v_x^2 = v_{x0}^2 + 2 a_x (x - x_0)$

**Dynamics & Circular Motion**
- $\vec{a} = \frac{\sum \vec{F}}{m} = \frac{\vec{F}_{\text{net}}}{m}$
- $|\vec{F}_f| \le \mu |\vec{F}_n|$
- $a_c = \frac{v^2}{r}$
- $|\vec{F}_g| = G\frac{m_1 m_2}{r^2}$, $\vec{g} = \frac{\vec{F}_g}{m}$
- $|\vec{F}_s| = k|\vec{x}|$

**Energy**
- $K = \frac{1}{2} m v^2$
- $\Delta E = W = F_\parallel d = F d \cos\theta$
- $P = \frac{\Delta E}{\Delta t}$
- $\Delta U_g = m g \Delta y$, $U_G = -\frac{G m_1 m_2}{r}$
- $U_s = \frac{1}{2} k x^2$

**Momentum**
- $\vec{p} = m\vec{v}$
- $\Delta \vec{p} = \vec{F}\Delta t$

**Simple Harmonic Motion**
- $T = \frac{2\pi}{\omega} = \frac{1}{f}$
- $T_s = 2\pi\sqrt{\frac{m}{k}}$
- $T_p = 2\pi\sqrt{\frac{\ell}{g}}$

**Torque & Rotational Motion**
- $\theta = \theta_0 + \omega_0 t + \frac{1}{2}\alpha t^2$, $\omega = \omega_0 + \alpha t$
- $x = A\cos(2\pi f t)$
- $\alpha = \frac{\sum \tau}{I} = \frac{\tau_{\text{net}}}{I}$
- $\tau = r_\perp F = r F \sin\theta$
- $L = I\omega$, $\Delta L = \tau \Delta t$
- $K_{\text{rot}} = \frac{1}{2} I \omega^2$
""",
    "ap-physics-c-mech": r"""
**Constants**
- $g = 9.8\text{ m/s}^2$, $G = 6.67 \times 10^{-11}\text{ m}^3/(\text{kg}\cdot\text{s}^2)$

**Kinematics & Newton's Laws**
- $v_x = v_{x0} + a_x t$, $x = x_0 + v_{x0}t + \frac{1}{2}a_x t^2$, $v_x^2 = v_{x0}^2 + 2a_x(x - x_0)$
- $\vec{a} = \frac{\sum \vec{F}}{m} = \frac{\vec{F}_{\text{net}}}{m}$, $\vec{F} = \frac{d\vec{p}}{dt}$
- $|\vec{F}_f| \le \mu |\vec{F}_N|$, $\vec{F}_s = -k\Delta\vec{x}$

**Work, Energy, and Power**
- $\Delta E = W = \int \vec{F}\cdot d\vec{r}$
- $K = \frac{1}{2}mv^2$, $P = \frac{dE}{dt} = \vec{F}\cdot\vec{v}$
- $\Delta U_g = mg\Delta h$, $U_s = \frac{1}{2}k(\Delta x)^2$, $F_x = -\frac{dU}{dx}$

**Linear Momentum & Center of Mass**
- $\vec{p} = m\vec{v}$, $\vec{J} = \int \vec{F}\,dt = \Delta\vec{p}$
- $\vec{x}_{\text{cm}} = \frac{\sum m_i x_i}{\sum m_i}$

**Rotation & Angular Momentum**
- $a_c = \frac{v^2}{r} = \omega^2 r$, $v = r\omega$
- $\vec{\tau} = \vec{r} \times \vec{F}$, $\vec{\alpha} = \frac{\sum \vec{\tau}}{I}$
- $I = \int r^2\,dm = \sum m_i r_i^2$, $I = I_{\text{cm}} + M d^2$ (Parallel-Axis Theorem)
- $\vec{L} = \vec{r} \times \vec{p} = I\vec{\omega}$, $K_{\text{rot}} = \frac{1}{2}I\omega^2$
- $\omega = \omega_0 + \alpha t$, $\theta = \theta_0 + \omega_0 t + \frac{1}{2}\alpha t^2$

**Oscillations & Gravitation**
- $x = x_{\max}\cos(\omega t + \phi)$, $T = \frac{2\pi}{\omega} = \frac{1}{f}$
- $T_s = 2\pi\sqrt{\frac{m}{k}}$, $T_p = 2\pi\sqrt{\frac{\ell}{g}}$
- $|\vec{F}_G| = \frac{G m_1 m_2}{r^2}$, $U_G = -\frac{G m_1 m_2}{r}$
""",
    "ap-physics-c-em": r"""
**Constants**
- $\varepsilon_0 = 8.85 \times 10^{-12}\text{ C}^2/(\text{N}\cdot\text{m}^2)$, $k = \frac{1}{4\pi\varepsilon_0} = 9.0 \times 10^9\text{ N}\cdot\text{m}^2/\text{C}^2$
- $e = 1.60 \times 10^{-19}\text{ C}$, $\mu_0 = 4\pi \times 10^{-7}\text{ T}\cdot\text{m/A}$

**Electrostatics & Gauss's Law**
- $|\vec{F}_E| = \frac{1}{4\pi\varepsilon_0}\frac{|q_1 q_2|}{r^2}$, $\vec{E} = \frac{\vec{F}_E}{q}$
- $\oint \vec{E}\cdot d\vec{A} = \frac{Q_{\text{enc}}}{\varepsilon_0}$
- $E_x = -\frac{dV}{dx}$, $\Delta V = -\int \vec{E}\cdot d\vec{r}$
- $V = \frac{1}{4\pi\varepsilon_0}\sum \frac{q_i}{r_i}$, $U_E = qV = \frac{1}{4\pi\varepsilon_0}\frac{q_1 q_2}{r}$

**Capacitors & Dielectrics**
- $\Delta V = \frac{Q}{C}$, $C = \frac{\kappa\varepsilon_0 A}{d}$
- $C_p = \sum C_i$, $\frac{1}{C_s} = \sum \frac{1}{C_i}$
- $U_C = \frac{1}{2} Q\Delta V = \frac{1}{2} C(\Delta V)^2$

**Electric Circuits**
- $I = \frac{dQ}{dt}$, $R = \frac{\rho \ell}{A}$, $\vec{E} = \rho\vec{J}$, $I = Nev_d A$
- $I = \frac{\Delta V}{R}$, $R_s = \sum R_i$, $\frac{1}{R_p} = \sum \frac{1}{R_i}$
- $P = I\Delta V = I^2 R = \frac{(\Delta V)^2}{R}$

**Magnetic Fields & Electromagnetism**
- $\vec{F}_M = q\vec{v} \times \vec{B}$, $\vec{F}_M = \int I\,d\vec{\ell} \times \vec{B}$
- $d\vec{B} = \frac{\mu_0}{4\pi}\frac{I\,d\vec{\ell} \times \hat{r}}{r^2}$ (Biot-Savart Law)
- $\oint \vec{B}\cdot d\vec{\ell} = \mu_0 I_{\text{enc}}$ (Ampère's Law), $B_s = \mu_0 n I$
- $\Phi_B = \int \vec{B}\cdot d\vec{A}$, $\mathcal{E} = \oint \vec{E}\cdot d\vec{\ell} = -\frac{d\Phi_B}{dt}$ (Faraday's Law)
- $\mathcal{E}_L = -L\frac{dI}{dt}$, $U_L = \frac{1}{2}L I^2$
""",
    "ap-chemistry": r"""
**Constants**
- $R = 8.314\text{ J/(mol}\cdot\text{K)} = 0.08206\text{ L}\cdot\text{atm/(mol}\cdot\text{K)}$
- $N_A = 6.022 \times 10^{23}\text{ mol}^{-1}$, $h = 6.626 \times 10^{-34}\text{ J}\cdot\text{s}$, $c = 2.998 \times 10^8\text{ m/s}$
- $F = 96,485\text{ C/mol } e^-$, $K_w = 1.0 \times 10^{-14}$ at $25^\circ\text{C}$

**Atomic Structure**
- $E = h\nu$, $c = \lambda\nu$

**Equilibrium**
- $K_c = \frac{[C]^c[D]^d}{[A]^a[B]^b}$, $K_p = \frac{(P_C)^c(P_D)^d}{(P_A)^a(P_B)^b}$
- $K_a = \frac{[H^+][A^-]}{[HA]}$, $K_b = \frac{[OH^-][HB^+]}{[B]}$, $K_w = [H^+][OH^-] = K_a K_b$
- $\text{pH} = -\log[H^+]$, $\text{pOH} = -\log[OH^-]$, $14 = \text{pH} + \text{pOH}$
- $\text{pH} = \text{p}K_a + \log\frac{[A^-]}{[HA]}$, $\text{p}K_a = -\log K_a$, $\text{p}K_b = -\log K_b$

**Kinetics**
- $[A]_t - [A]_0 = -kt$ (Zero order)
- $\ln[A]_t - \ln[A]_0 = -kt$, $t_{1/2} = \frac{0.693}{k}$ (First order)
- $\frac{1}{[A]_t} - \frac{1}{[A]_0} = kt$ (Second order)

**Gases, Liquids, and Solutions**
- $PV = nRT$, $P_A = P_{\text{total}} \times X_A$, $P_{\text{total}} = P_A + P_B + P_C + \dots$
- $n = \frac{m}{M}$, $K = {}^\circ\text{C} + 273.15$, $M = \frac{\text{mol solute}}{\text{L solution}}$
- $A = \varepsilon b c$ (Beer-Lambert Law)

**Thermodynamics & Electrochemistry**
- $q = mc\Delta T$
- $\Delta S^\circ = \sum S^\circ(\text{products}) - \sum S^\circ(\text{reactants})$
- $\Delta H^\circ = \sum \Delta H_f^\circ(\text{products}) - \sum \Delta H_f^\circ(\text{reactants})$
- $\Delta G^\circ = \sum \Delta G_f^\circ(\text{products}) - \sum \Delta G_f^\circ(\text{reactants})$
- $\Delta G^\circ = \Delta H^\circ - T\Delta S^\circ = -RT\ln K = -nFE^\circ$
- $I = \frac{q}{t}$, $E_{\text{cell}} = E^\circ_{\text{cell}} - \frac{RT}{nF}\ln Q$
""",
    "ap-statistics": r"""
**Descriptive Statistics**
- $\bar{x} = \frac{1}{n}\sum x_i$, $s_x = \sqrt{\frac{1}{n-1}\sum (x_i - \bar{x})^2}$
- $\hat{y} = a + bx$, $b = r\frac{s_y}{s_x}$, $a = \bar{y} - b\bar{x}$
- $r = \frac{1}{n-1}\sum\left(\frac{x_i - \bar{x}}{s_x}\right)\left(\frac{y_i - \bar{y}}{s_y}\right)$

**Probability & Random Variables**
- $P(A \cup B) = P(A) + P(B) - P(A \cap B)$, $P(A \mid B) = \frac{P(A \cap B)}{P(B)}$
- $\mu_X = E(X) = \sum x_i p_i$, $\sigma_X = \sqrt{\sum (x_i - \mu_X)^2 p_i}$
- Binomial: $P(X = k) = \binom{n}{k} p^k (1-p)^{n-k}$, $\mu_X = np$, $\sigma_X = \sqrt{np(1-p)}$
- Geometric: $P(X = k) = (1-p)^{k-1} p$, $\mu_X = \frac{1}{p}$, $\sigma_X = \frac{\sqrt{1-p}}{p}$

**Sampling Distributions & Inference**
- Standardized test statistic: $\frac{\text{statistic} - \text{parameter}}{\text{standard error of statistic}}$
- Confidence interval: $\text{statistic} \pm (\text{critical value}) \cdot (\text{standard error})$
- One proportion $\hat{p}$: $\mu_{\hat{p}} = p$, $\sigma_{\hat{p}} = \sqrt{\frac{p(1-p)}{n}}$, $\text{SE}_{\hat{p}} = \sqrt{\frac{\hat{p}(1-\hat{p})}{n}}$
- Two proportions $\hat{p}_1 - \hat{p}_2$: $\text{SE} = \sqrt{\frac{\hat{p}_1(1-\hat{p}_1)}{n_1} + \frac{\hat{p}_2(1-\hat{p}_2)}{n_2}}$ (pooled $\hat{p}_c$ for $H_0: p_1 = p_2$)
- One mean $\bar{x}$: $\mu_{\bar{x}} = \mu$, $\sigma_{\bar{x}} = \frac{\sigma}{\sqrt{n}}$, $\text{SE}_{\bar{x}} = \frac{s}{\sqrt{n}}$
- Two means $\bar{x}_1 - \bar{x}_2$: $\text{SE} = \sqrt{\frac{s_1^2}{n_1} + \frac{s_2^2}{n_2}}$
- Chi-square: $\chi^2 = \sum \frac{(O - E)^2}{E}$
- Regression slope $b$: $\text{SE}_b = \frac{s}{s_x \sqrt{n-1}}$, $\text{df} = n - 2$
""",
    "ap-biology": r"""
**Statistical Analysis & Probability**
- Mean: $\bar{x} = \frac{1}{n}\sum_{i=1}^n x_i$
- Standard Deviation: $s = \sqrt{\frac{\sum(x_i - \bar{x})^2}{n-1}}$, Standard Error: $SE_{\bar{x}} = \frac{s}{\sqrt{n}}$
- Chi-Square: $\chi^2 = \sum \frac{(o - e)^2}{e}$
- Laws of Probability: $P(A \text{ and } B) = P(A)\cdot P(B)$; $P(A \text{ or } B) = P(A) + P(B) - P(A \text{ and } B)$
- Hardy-Weinberg Equilibrium: $p^2 + 2pq + q^2 = 1$, $p + q = 1$

**Rate, Population Growth & Diversity**
- Rate: $\frac{dY}{dt}$
- Population Growth: $\frac{dN}{dt} = B - D$, Exponential: $\frac{dN}{dt} = r_{\max} N$
- Logistic Growth: $\frac{dN}{dt} = r_{\max} N \left(\frac{K - N}{K}\right)$
- Simpson's Diversity Index: $1 - \sum \left(\frac{n}{N}\right)^2$

**Water Potential, Dilution & pH**
- Water Potential: $\Psi = \Psi_p + \Psi_s$
- Solute Potential: $\Psi_s = -iCRT$ ($R = 0.0831\text{ L}\cdot\text{bar/(mol}\cdot\text{K)}$)
- Dilution: $C_1 V_1 = C_2 V_2$
- $\text{pH} = -\log[H^+]$

**Surface Area & Volume**
- Sphere: $V = \frac{4}{3}\pi r^3$, $SA = 4\pi r^2$
- Cube: $V = s^3$, $SA = 6s^2$
- Cylinder: $V = \pi r^2 h$, $SA = 2\pi r h + 2\pi r^2$
- Rectangular Solid: $V = lwh$, $SA = 2lh + 2lw + 2wh$
""",
}


def get_formula_sheet(course_slug: str | None) -> str:
    """Return the official AP formula sheet markdown for the given course slug."""
    if not course_slug:
        return ""
    return FORMULA_SHEETS.get(course_slug, "")
