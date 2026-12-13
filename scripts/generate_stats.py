"""Generate 300 verified AP Statistics questions across all 9 CED units (mostly hard)."""

from __future__ import annotations

import math
from pathlib import Path

from seed_lib import make_mcq, validate_batch, write_seed_sql

SLUG = "ap-statistics"
OUT = Path(__file__).resolve().parents[1] / "supabase" / "migrations" / "20261213181500_seed_ap_statistics_300.sql"


def q(
    sk: str,
    u: int,
    topic: str,
    elo: int,
    prompt: str,
    ans: str,
    dists: list[str],
    expl: str,
) -> dict:
    return make_mcq(SLUG, sk, u, topic, elo, prompt, ans, dists, expl, qtype="stimulus_mcq", sympy_verified=False)


# ---------------------------------------------------------------------------
# Unit 1: Exploring One-Variable Data (34)
# ---------------------------------------------------------------------------
def build_unit1() -> list[dict]:
    qs: list[dict] = []
    # 1A. z-scores & normal distribution transformations (12)
    z_cases = [
        (70, 8, 86, 1300), (100, 15, 130, 1300), (50, 4, 42, 1350), (200, 25, 150, 1350),
        (64, 5, 79, 1400), (80, 10, 65, 1400), (120, 12, 138, 1450), (45, 6, 36, 1450),
        (500, 40, 560, 1500), (30, 2.5, 35, 1500), (85, 5, 72.5, 1550), (110, 8, 130, 1550),
    ]
    for i, (mu, sd, x, elo) in enumerate(z_cases, 1):
        z = (x - mu) / sd
        z_str = f"{z:.2f}".rstrip("0").rstrip(".")
        d1 = f"{-z:.2f}".rstrip("0").rstrip(".")
        d2 = f"{(z / 2):.2f}".rstrip("0").rstrip(".")
        d3 = f"{(z + 1):.2f}".rstrip("0").rstrip(".")
        prompt = (
            f"Scores on an exam are approximately Normal with mean $\\mu = {mu}$ and standard deviation $\\sigma = {sd}$. "
            f"What is the $z$-score for a student who scored $x = {x}$?"
        )
        expl = f"The standardized score is $z = (x - \\mu) / \\sigma = ({x} - {mu}) / {sd} = {z_str}$."
        qs.append(q(f"stat-u1-zscore-{i:02d}", 1, "normal-distribution", elo, prompt, z_str, [d1, d2, d3], expl))

    # 1B. Linear transformation of mean and standard deviation (10)
    lin_cases = [
        (20, 4, 3, 10, 1400), (50, 6, 2, -5, 1400), (15, 2, 5, 12, 1450), (80, 10, 1.5, 20, 1450),
        (40, 8, 0.5, 15, 1500), (12, 3, 4, -8, 1500), (100, 12, 2, 25, 1550), (30, 5, 3, -10, 1550),
        (60, 4, 2.5, 5, 1600), (25, 6, 4, 18, 1600),
    ]
    for i, (m, s, a, b, elo) in enumerate(lin_cases, 1):
        new_m = a * m + b
        new_s = abs(a) * s
        nm_s = f"{new_m:.1f}".rstrip("0").rstrip(".")
        ns_s = f"{new_s:.1f}".rstrip("0").rstrip(".")
        sign = f"+ {b}" if b >= 0 else f"- {abs(b)}"
        prompt = (
            f"A dataset $X$ has mean ${m}$ and standard deviation ${s}$. "
            f"Each observation is transformed using $Y = {a}X {sign}$. "
            f"What are the mean and standard deviation of $Y$?"
        )
        ans = f"Mean {nm_s}, standard deviation {ns_s}"
        d1 = f"Mean {nm_s}, standard deviation {f'{new_s + abs(b):.1f}'.rstrip('0').rstrip('.')}"
        d2 = f"Mean {f'{a * m:.1f}'.rstrip('0').rstrip('.')}, standard deviation {ns_s}"
        d3 = f"Mean {nm_s}, standard deviation {s}"
        expl = f"Multiplying by {a} scales both mean and SD, while shifting by {b} changes only the mean, giving mean {nm_s} and SD {ns_s}."
        qs.append(q(f"stat-u1-lintrans-{i:02d}", 1, "transformations", elo, prompt, ans, [d1, d2, d3], expl))

    # 1C. IQR outlier rule & skewness/resistance concepts (12)
    u1_concepts = [
        ("iqr-hi-1", "outliers", 1450,
         "A distribution has $Q_1 = 24$ and $Q_3 = 40$. Using the $1.5 \\times \\text{IQR}$ rule, what is the upper fence for identifying high outliers?",
         "64", ["56", "48", "72"],
         "With $\\text{IQR} = 40 - 24 = 16$, the upper fence is $Q_3 + 1.5(16) = 40 + 24 = 64$."),
        ("iqr-lo-1", "outliers", 1450,
         "A distribution has $Q_1 = 35$ and $Q_3 = 55$. Using the $1.5 \\times \\text{IQR}$ rule, what is the lower fence for identifying low outliers?",
         "5", ["15", "20", "10"],
         "With $\\text{IQR} = 55 - 35 = 20$, the lower fence is $Q_1 - 1.5(20) = 35 - 30 = 5$."),
        ("iqr-hi-2", "outliers", 1500,
         "A dataset has $Q_1 = 12$ and $Q_3 = 20$. Which observation would be flagged as a high outlier under the $1.5 \\times \\text{IQR}$ rule?",
         "33", ["32", "28", "30"],
         "Since $\\text{IQR} = 8$, the upper fence is $20 + 1.5(8) = 32$, so strictly greater than 32 (33) is an outlier."),
        ("skew-right", "shape-center", 1300,
         "Household incomes in a large city are strongly skewed to the right. How do the mean and median typically compare?",
         "The mean is greater than the median",
         ["The mean is less than the median", "The mean and median are equal", "The median cannot be computed for skewed data"],
         "Right-skewed distributions have a long upper tail that pulls the non-resistant mean above the median."),
        ("skew-left", "shape-center", 1350,
         "Exam scores on an easy quiz are strongly skewed to the left because a few students scored near zero. Which summary pair is most appropriate?",
         "Median and IQR",
         ["Mean and standard deviation", "Mean and range", "Mode and variance"],
         "The median and IQR are resistant to skewness and outliers, unlike the mean and standard deviation."),
        ("outlier-add", "resistance", 1450,
         "A researcher accidentally adds 500 to the single largest value in a dataset of 50 observations. Which measure is guaranteed to remain unchanged?",
         "The median",
         ["The mean", "The standard deviation", "The range"],
         "Increasing only the maximum leaves the middle ordered position unchanged, so the median stays identical."),
        ("emp-rule-68", "normal-distribution", 1300,
         "Adult heights in a population are approximately Normal with mean 68 inches and standard deviation 3 inches. Roughly what percent lie between 65 and 71 inches?",
         "68%", ["95%", "99.7%", "34%"],
         "The interval 65 to 71 is within 1 standard deviation of the mean, containing about 68% under the Empirical Rule."),
        ("emp-rule-95", "normal-distribution", 1350,
         "Battery lifetimes are approximately Normal with mean 40 hours and standard deviation 4 hours. Roughly what percent last MORE than 48 hours?",
         "2.5%", ["5%", "16%", "0.15%"],
         "48 hours is 2 standard deviations above the mean; 95% lie within 2 SDs, leaving 2.5% in the upper tail."),
        ("emp-rule-tail", "normal-distribution", 1500,
         "Lengths of bolts are Normal with $\\mu = 10$ cm and $\\sigma = 0.2$ cm. About what percent of bolts are between 9.6 cm and 10.2 cm?",
         "81.5%", ["68%", "84%", "95%"],
         "From $-2\\sigma$ to $0$ is 47.5% and from $0$ to $+1\\sigma$ is 34%, totaling 81.5%."),
        ("sd-zero", "spread", 1400,
         "When is the sample standard deviation of a quantitative dataset equal to zero?",
         "Only when every observation in the dataset has the exact same value",
         ["Whenever the mean is zero", "Whenever the distribution is symmetric", "Whenever there are no outliers"],
         "Standard deviation measures typical distance from the mean; it is 0 only if all deviations are 0."),
        ("percentile", "position", 1400,
         "A runner's finish time is at the 20th percentile of all race times (where shorter times are faster). What does this mean?",
         "About 20% of runners finished in the same time or faster than this runner",
         ["This runner was faster than 20% of runners", "This runner finished 20 seconds behind the mean", "80% of runners finished faster than this runner"],
         "The $k$th percentile is the value at or below which $k$% of observations fall."),
        ("boxplot-shape", "graphs", 1500,
         "A boxplot shows a median near $Q_1$ and a much longer right whisker than left whisker, with three high outliers. What is the shape?",
         "Strongly skewed to the right",
         ["Strongly skewed to the left", "Approximately symmetric", "Uniform"],
         "A longer upper whisker and high outliers indicate a long right tail, meaning right-skewed."),
    ]
    for slug, topic, elo, prompt, ans, dists, expl in u1_concepts:
        qs.append(q(f"stat-u1-{slug}", 1, topic, elo, prompt, ans, dists, expl))
    return qs


# ---------------------------------------------------------------------------
# Unit 2: Exploring Two-Variable Data (34)
# ---------------------------------------------------------------------------
def build_unit2() -> list[dict]:
    qs: list[dict] = []
    # 2A. LSRL predictions & residuals (12)
    res_cases = [
        (10, 2.5, 4, 23, 1350), (5, 4, 6, 25, 1350), (100, -3, 10, 64, 1400), (20, 1.5, 8, 35, 1400),
        (12, 3, 5, 22, 1450), (50, -2, 15, 25, 1450), (8, 2, 10, 31, 1500), (40, -0.5, 20, 26, 1500),
        (15, 6, 3, 30, 1550), (200, -5, 12, 148, 1550), (4, 1.2, 10, 19, 1600), (30, 2.5, 6, 41, 1600),
    ]
    for i, (a, b, x, y_obs, elo) in enumerate(res_cases, 1):
        y_hat = a + b * x
        resid = y_obs - y_hat
        r_str = f"{resid:.1f}".rstrip("0").rstrip(".")
        d1 = f"{-resid:.1f}".rstrip("0").rstrip(".")
        d2 = f"{y_hat:.1f}".rstrip("0").rstrip(".")
        d3 = f"{resid + b:.1f}".rstrip("0").rstrip(".")
        sign = f"+ {b}x" if b >= 0 else f"- {abs(b)}x"
        prompt = (
            f"A least-squares regression line is $\\hat{{y}} = {a} {sign}$. "
            f"An observation has $x = {x}$ and actual value $y = {y_obs}$. "
            f"What is the residual ($y - \\hat{{y}}$) for this observation?"
        )
        expl = f"The predicted value is $\\hat{{y}} = {a} {sign.replace('x', f'({x})')} = {y_hat:g}$, so the residual is $y - \\hat{{y}} = {y_obs} - {y_hat:g} = {r_str}$."
        qs.append(q(f"stat-u2-resid-{i:02d}", 2, "residuals", elo, prompt, r_str, [d1, d2, d3], expl))

    # 2B. Slope formula b = r * (sy / sx) and r^2 interpretation (10)
    slope_cases = [
        (0.8, 10, 4, 1400), (-0.6, 15, 5, 1450), (0.75, 12, 3, 1450), (-0.8, 20, 8, 1500),
        (0.5, 18, 6, 1500), (0.9, 10, 2, 1550), (-0.4, 25, 5, 1550), (0.6, 14, 7, 1600),
        (-0.75, 16, 4, 1600), (0.85, 20, 10, 1650),
    ]
    for i, (r, sy, sx, elo) in enumerate(slope_cases, 1):
        b = r * (sy / sx)
        b_str = f"{b:.2f}".rstrip("0").rstrip(".")
        d1 = f"{r * (sx / sy):.2f}".rstrip("0").rstrip(".")
        d2 = f"{-b:.2f}".rstrip("0").rstrip(".")
        d3 = f"{(sy / sx):.2f}".rstrip("0").rstrip(".")
        prompt = (
            f"For two quantitative variables, the correlation is $r = {r}$, the standard deviation of $x$ is $s_x = {sx}$, "
            f"and the standard deviation of $y$ is $s_y = {sy}$. "
            f"What is the slope $b$ of the least-squares regression line predicting $y$ from $x$?"
        )
        expl = f"Using $b = r (s_y / s_x) = {r} \\times ({sy} / {sx}) = {b_str}$."
        qs.append(q(f"stat-u2-slope-{i:02d}", 2, "lsrl-slope", elo, prompt, b_str, [d1, d2, d3], expl))

    # 2C. Correlation, residual plots, leverage/influential points, transformations (12)
    u2_concepts = [
        ("r-units", "correlation", 1350,
         "Height in inches and weight in pounds have correlation $r = 0.72$. If height is converted to centimeters and weight to kilograms, what is the new correlation?",
         "0.72", ["0.72 divided by 2.54", "0.72 times 2.2", "0.5184"],
         "Correlation $r$ is unitless and invariant under positive linear transformations of $x$ or $y$."),
        ("r2-interp", "r-squared", 1400,
         "A linear regression of fuel economy ($y$) on car weight ($x$) gives $r = -0.80$. What percent of the variation in fuel economy is explained by the linear relationship with weight?",
         "64%", ["80%", "20%", "36%"],
         "The coefficient of determination is $r^2 = (-0.80)^2 = 0.64$, meaning 64% of the variability in $y$ is explained."),
        ("resid-curve", "residual-plots", 1450,
         "A residual plot for a linear regression shows a clear U-shaped curved pattern. What does this indicate?",
         "A linear model is not appropriate for the data",
         ["The correlation must be negative", "The slope is statistically zero", "There are no outliers in the data"],
         "A curved pattern in the residuals shows systematic nonlinear structure that a linear model fails to capture."),
        ("extrap", "extrapolation", 1400,
         "A regression model built from children aged 2 to 10 predicts height from age. Why is using it to predict the height of a 40-year-old unreliable?",
         "It is extrapolation far beyond the domain of the observed data",
         ["The residual will always be zero", "Age is a categorical variable", "Correlation cannot exceed 1"],
         "Extrapolation assumes the linear trend continues outside the observed $x$-range, which is often false."),
        ("high-lev", "influential-points", 1550,
         "An observation has an extreme $x$-value far from $\\bar{x}$ and lies far off the trend of the other points. How does removing it affect the LSRL?",
         "It is an influential point that substantially changes the slope and correlation",
         ["It has zero effect on the slope", "It only changes the $y$-intercept by 1", "It makes all residuals negative"],
         "High-leverage points with large vertical deviation strongly pull the LSRL slope and correlation."),
        ("mean-point", "lsrl-properties", 1450,
         "Which point is ALWAYS guaranteed to lie on the least-squares regression line?",
         "The point of averages (x-bar, y-bar)",
         ["The origin (0, 0)", "The median point (Mx, My)", "The point with the largest residual"],
         "By the normal equations of least squares, $\\hat{y} = a + b\\bar{x} = \\bar{y}$, so $(\\bar{x}, \\bar{y})$ always lies on the line."),
        ("resid-sum", "residuals", 1400,
         "For any least-squares regression line fit to a dataset, what is the exact sum of all residuals?",
         "0", ["1", "The slope $b$", "The standard error $s$"],
         "Least-squares estimation balances positive and negative residuals so that $\\sum (y_i - \\hat{y}_i) = 0$."),
        ("corr-caus", "correlation", 1300,
         "A strong positive correlation ($r = 0.91$) is observed between city ice cream sales and crime rates. What can we conclude?",
         "Association alone does not prove causation; a lurking variable like warm weather may drive both",
         ["Ice cream consumption causes crime", "Crime increases demand for ice cream", "The correlation must be computed incorrectly"],
         "Observational correlation cannot establish cause and effect because of potential confounding variables."),
        ("exp-trans", "nonlinear-models", 1550,
         "A scatterplot of $(x, y)$ curves upward exponentially, while a scatterplot of $(x, \\ln y)$ is strongly linear. Which model best describes $y$ as a function of $x$?",
         "An exponential model",
         ["A power model", "A linear model", "A uniform model"],
         "Linearizing $y$ with $\\ln y$ against untransformed $x$ corresponds to an exponential relationship $y = a e^{bx}$."),
        ("pow-trans", "nonlinear-models", 1600,
         "A scatterplot of $(\\ln x, \\ln y)$ is strongly linear with slope 2.5. Which type of relationship best describes $y$ as a function of $x$?",
         "A power model",
         ["An exponential model", "A linear model", "A logarithmic model"],
         "When $\\ln y$ is linear in $\\ln x$, exponentiating yields a power model $y = a x^{2.5}$."),
        ("s-interp", "lsrl-properties", 1500,
         "In regression output, the standard deviation of the residuals is $s = 4.2$ points. How is $s$ interpreted?",
         "Actual $y$-values typically differ from the LSRL predicted values by about 4.2 points",
         ["The slope changes by 4.2 per unit of $x$", "4.2% of the variation in $y$ is unexplained", "The mean residual is 4.2 points"],
         "The residual standard deviation $s$ measures the typical size of prediction errors around the LSRL."),
        ("cond-dist", "categorical-two-way", 1450,
         "In a two-way table of Grade Level vs Preferred Sport, how do you check for an association between the two categorical variables?",
         "Compare the conditional distributions of Preferred Sport across each Grade Level",
         ["Compare only the grand total to the row totals", "Compute the correlation $r$", "Check whether the table has an even number of cells"],
         "Two categorical variables are associated if the conditional distributions of one variable differ across categories of the other."),
    ]
    for slug, topic, elo, prompt, ans, dists, expl in u2_concepts:
        qs.append(q(f"stat-u2-{slug}", 2, topic, elo, prompt, ans, dists, expl))
    return qs


# ---------------------------------------------------------------------------
# Unit 3: Collecting Data (33)
# ---------------------------------------------------------------------------
def build_unit3() -> list[dict]:
    qs: list[dict] = []
    # 11 core sampling & experimental design concepts x 3 = 33
    u3 = [
        ("srs", "sampling", 1350, "Simple random sample (SRS)",
         "A school assigns every student a unique ID and uses a random number generator to pick 100 students so every group of 100 has an equal chance of selection.",
         "gives every individual and every possible sample of size $n$ an equal chance of being chosen",
         "Convenience sample", "selects individuals who are easiest to reach, introducing selection bias",
         "Cluster sample", "Voluntary response sample"),
        ("stratified", "sampling", 1450, "Stratified random sample",
         "A university divides students into freshmen, sophomores, juniors, and seniors, then takes an SRS from each class year to guarantee proportional representation.",
         "divides the population into homogeneous strata and randomly samples from every stratum to reduce variability",
         "Cluster sample", "randomly selects entire heterogeneous groups and surveys everyone inside the chosen groups",
         "Systematic sample", "Convenience sample"),
        ("cluster", "sampling", 1450, "Cluster sample",
         "An airline randomly selects 15 flights from the day's schedule and surveys every passenger aboard those 15 flights.",
         "randomly selects intact groups (clusters) and observes all individuals within the chosen clusters",
         "Stratified random sample", "samples a subset from every homogeneous stratum in the population",
         "Census", "Voluntary response sample"),
        ("undercov", "bias", 1400, "Undercoverage bias",
         "A city phone poll dials only landline numbers, systematically leaving out younger residents who use only cell phones.",
         "occurs when some groups in the population are left out of the sampling frame",
         "Nonresponse bias", "occurs when selected individuals cannot be contacted or refuse to participate",
         "Response bias", "Random assignment"),
        ("nonresp", "bias", 1400, "Nonresponse bias",
         "A mailed survey is sent to 1,000 randomly chosen alumni, but only 120 return it, mostly those with strong opinions.",
         "occurs when a large fraction of sampled individuals fail to respond and differ from respondents",
         "Undercoverage bias", "occurs when part of the population has zero chance of being selected",
         "Blocking", "Double blinding"),
        ("vol-resp", "bias", 1350, "Voluntary response bias",
         "A radio host asks listeners to call in to vote on a new tax, attracting mostly callers with extreme views.",
         "results from self-selection because people with strong opinions are much more likely to participate",
         "Simple random sampling", "uses chance selection so every sample of size $n$ is equally likely",
         "Matched pairs", "Stratification"),
        ("confound", "experiments", 1500, "Confounding",
         "In an observational study, students who take tutoring also study twice as many hours at home, making it impossible to separate tutoring's effect from study time.",
         "occurs when two variables are associated in a way that their effects on the response cannot be distinguished",
         "Replication", "assigns treatments to enough experimental units to reduce chance variation",
         "Blinding", "Placebo effect"),
        ("rand-assign", "experiments", 1450, "Random assignment",
         "Volunteers are randomly split into a new-drug group and a placebo group so lurking variables balance out across treatments.",
         "creates roughly equivalent treatment groups on average, enabling cause-and-effect conclusions",
         "Random sampling", "selects a representative subset from a population to generalize results",
         "Convenience sampling", "Voluntary response"),
        ("block-design", "experiments", 1550, "Randomized block design",
         "Because soil moisture strongly affects crop yield, a farmer groups plots into wet and dry blocks and randomly assigns fertilizers within each block.",
         "groups experimental units by a known source of variability before randomly assigning treatments within each block",
         "Completely randomized design", "assigns treatments randomly across all units without grouping first",
         "Cluster sampling", "Observational study"),
        ("matched-pairs", "experiments", 1550, "Matched-pairs design",
         "Each runner tests Shoe A on one randomly chosen foot and Shoe B on the other foot, comparing wear on the same runner.",
         "pairs similar units or uses each subject as their own control with randomized treatment order",
         "Observational study", "records variables without imposing any treatment",
         "Stratified sample", "Convenience sample"),
        ("double-blind", "experiments", 1450, "Double-blind experiment",
         "Neither the patients nor the doctors evaluating symptoms know who received the active medication versus the placebo.",
         "prevents both subject expectations and evaluator bias from distorting the measured response",
         "Single-blind experiment", "keeps treatment identity hidden from only one party",
         "Census", "Undercoverage"),
    ]
    for slug, topic, elo, cname, scen, mech, contrast, c_why, d1, d2 in u3:
        qs.append(q(f"stat-u3-{slug}-app", 3, topic, elo,
                    f"{scen}\n\nWhich statistical concept BEST describes this?",
                    cname, [contrast, d1, d2], f"{cname} {mech}."))
        qs.append(q(f"stat-u3-{slug}-mech", 3, topic, min(1650, elo + 50),
                    f"What is the primary purpose or characteristic of **{cname}**?",
                    f"It {mech}", [f"It {c_why}", f"It is identical to {d1}", "It eliminates all sampling variability"],
                    f"{cname} {mech}."))
        qs.append(q(f"stat-u3-{slug}-diff", 3, topic, min(1650, elo + 100),
                    f"How does **{contrast}** differ from **{cname}**?",
                    f"{contrast} {c_why}", [f"{contrast} {mech}", f"{cname} and {contrast} are synonyms", f"{contrast} is a type of {d2}"],
                    f"{contrast} {c_why}, whereas {cname} {mech}."))
    return qs


# ---------------------------------------------------------------------------
# Unit 4: Probability, Random Variables, and Probability Distributions (34)
# ---------------------------------------------------------------------------
def build_unit4() -> list[dict]:
    qs: list[dict] = []
    # 4A. General addition & independence / conditional probability (12)
    prob_cases = [
        (0.5, 0.4, 1350), (0.6, 0.3, 1350), (0.7, 0.2, 1400), (0.4, 0.4, 1400),
        (0.8, 0.5, 1450), (0.25, 0.4, 1450), (0.3, 0.5, 1500), (0.6, 0.5, 1500),
        (0.2, 0.6, 1550), (0.75, 0.4, 1550), (0.9, 0.2, 1600), (0.5, 0.5, 1600),
    ]
    for i, (pa, pb, elo) in enumerate(prob_cases, 1):
        p_and = round(pa * pb, 4)
        p_or = round(pa + pb - p_and, 4)
        ans = f"{p_or:.2f}".rstrip("0").rstrip(".")
        d1 = f"{round(pa + pb, 4):.2f}".rstrip("0").rstrip(".")
        d2 = f"{p_and:.2f}".rstrip("0").rstrip(".")
        d3 = f"{round(1 - p_or, 4):.2f}".rstrip("0").rstrip(".")
        if d1 == ans or float(d1) > 1.0:
            d1 = f"{round(max(pa, pb), 2):.2f}".rstrip("0").rstrip(".")
        if d3 == ans or d3 in (d1, d2):
            d3 = f"{round(pa + pb - 2 * p_and, 2):.2f}".rstrip("0").rstrip(".")
        prompt = (
            f"Events $A$ and $B$ are independent with $P(A) = {pa}$ and $P(B) = {pb}$. "
            f"What is $P(A \\text{{ or }} B)$?"
        )
        expl = f"By independence, $P(A \\text{{ and }} B) = ({pa})({pb}) = {p_and:g}$, so $P(A \\text{{ or }} B) = {pa} + {pb} - {p_and:g} = {ans}$."
        qs.append(q(f"stat-u4-indep-{i:02d}", 4, "probability-rules", elo, prompt, ans, [d1, d2, d3], expl))

    # 4B. Combining independent random variables: SD(X + Y) and SD(X - Y) (12)
    rv_cases = [
        (3, 4, "X + Y", 1450), (3, 4, "X - Y", 1500), (6, 8, "X + Y", 1450), (6, 8, "X - Y", 1500),
        (5, 12, "X + Y", 1500), (5, 12, "X - Y", 1550), (8, 15, "X + Y", 1550), (8, 15, "X - Y", 1600),
        (9, 12, "X + Y", 1550), (9, 12, "X - Y", 1600), (7, 24, "X + Y", 1600), (7, 24, "X - Y", 1650),
    ]
    for i, (sx, sy, expr, elo) in enumerate(rv_cases, 1):
        sd_c = int(round(math.hypot(sx, sy)))
        prompt = (
            f"Independent random variables $X$ and $Y$ have standard deviations $\\sigma_X = {sx}$ and $\\sigma_Y = {sy}$. "
            f"What is the standard deviation of ${expr}$?"
        )
        expl = f"Variances always add for independent variables (even for differences): $\\sigma = \\sqrt{{{sx}^2 + {sy}^2}} = \\sqrt{{{sx**2 + sy**2}}} = {sd_c}$."
        qs.append(q(f"stat-u4-comb-{i:02d}", 4, "combining-rvs", elo, prompt, str(sd_c),
                    [str(sx + sy), str(abs(sy - sx)), str(sx**2 + sy**2)], expl))

    # 4C. Binomial & Geometric mean/SD and conditions (10)
    binom_cases = [
        (100, 0.36, 1450), (100, 0.64, 1450), (25, 0.2, 1500), (64, 0.5, 1500),
        (400, 0.2, 1550), (144, 0.5, 1550), (36, 0.5, 1450), (100, 0.5, 1400),
        (256, 0.5, 1600), (400, 0.5, 1600),
    ]
    for i, (n, p, elo) in enumerate(binom_cases, 1):
        mu = n * p
        sd = math.sqrt(n * p * (1 - p))
        mu_s = f"{mu:.1f}".rstrip("0").rstrip(".")
        sd_s = f"{sd:.2f}".rstrip("0").rstrip(".")
        prompt = (
            f"A binomial random variable $X$ has $n = {n}$ independent trials with success probability $p = {p}$. "
            f"What are the mean $\\mu_X$ and standard deviation $\\sigma_X$?"
        )
        ans = f"Mean {mu_s}, SD {sd_s}"
        d1 = f"Mean {mu_s}, SD {f'{n * p * (1 - p):.2f}'.rstrip('0').rstrip('.')}"
        d2 = f"Mean {f'{mu / 2:.1f}'.rstrip('0').rstrip('.')}, SD {sd_s}"
        d3 = f"Mean {mu_s}, SD {f'{math.sqrt(n * p):.2f}'.rstrip('0').rstrip('.')}"
        expl = f"For Binomial($n, p$), $\\mu = np = {mu_s}$ and $\\sigma = \\sqrt{{np(1-p)}} = {sd_s}$."
        qs.append(q(f"stat-u4-binom-{i:02d}", 4, "binomial-distribution", elo, prompt, ans, [d1, d2, d3], expl))
    return qs


# ---------------------------------------------------------------------------
# Unit 5: Sampling Distributions (33)
# ---------------------------------------------------------------------------
def build_unit5() -> list[dict]:
    qs: list[dict] = []
    # 5A. Sampling distribution of x-bar: sigma / sqrt(n) (12)
    xbar_cases = [
        (50, 12, 16, 1350), (100, 20, 25, 1350), (80, 18, 36, 1400), (60, 14, 49, 1400),
        (200, 32, 64, 1450), (45, 27, 81, 1450), (120, 30, 100, 1500), (75, 24, 36, 1500),
        (90, 40, 64, 1550), (150, 36, 81, 1550), (300, 50, 100, 1600), (40, 15, 25, 1600),
    ]
    for i, (mu, sd, n, elo) in enumerate(xbar_cases, 1):
        se = sd / math.sqrt(n)
        se_s = f"{se:.2f}".rstrip("0").rstrip(".")
        prompt = (
            f"A population has mean $\\mu = {mu}$ and standard deviation $\\sigma = {sd}$. "
            f"For simple random samples of size $n = {n}$, what is the standard deviation of the sampling distribution of $\\bar{{x}}$?"
        )
        expl = f"The standard deviation of $\\bar{{x}}$ is $\\sigma_{{\\bar{{x}}}} = \\sigma / \\sqrt{{n}} = {sd} / \\sqrt{{{n}}} = {se_s}$."
        qs.append(q(f"stat-u5-xbar-{i:02d}", 5, "sampling-mean", elo, prompt, se_s,
                    [str(sd), f"{sd / n:.2f}".rstrip("0").rstrip("."), f"{sd * math.sqrt(n):.0f}"], expl))

    # 5B. Sampling distribution of p-hat: sqrt(p(1-p)/n) (11)
    phat_cases = [
        (0.5, 100, 1400), (0.5, 400, 1450), (0.2, 100, 1450), (0.8, 100, 1500),
        (0.5, 25, 1450), (0.2, 400, 1500), (0.8, 400, 1550), (0.36, 144, 1550),
        (0.64, 144, 1600), (0.1, 900, 1600), (0.5, 1600, 1650),
    ]
    for i, (p, n, elo) in enumerate(phat_cases, 1):
        se = math.sqrt(p * (1 - p) / n)
        se_s = f"{se:.4f}".rstrip("0").rstrip(".")
        d1 = f"{(p * (1 - p) / n):.4f}".rstrip("0").rstrip(".")
        d2 = f"{(se * 2):.4f}".rstrip("0").rstrip(".")
        d3 = f"{math.sqrt(p / n):.4f}".rstrip("0").rstrip(".")
        prompt = (
            f"In a large population, the true proportion of successes is $p = {p}$. "
            f"For random samples of size $n = {n}$ (satisfying the 10% condition), what is the standard deviation of $\\hat{{p}}$?"
        )
        expl = f"The standard deviation of $\\hat{{p}}$ is $\\sqrt{{p(1-p)/n}} = \\sqrt{{({p})({1 - p:g})/{n}}} = {se_s}$."
        qs.append(q(f"stat-u5-phat-{i:02d}", 5, "sampling-proportion", elo, prompt, se_s, [d1, d2, d3], expl))

    # 5C. CLT, 10% condition, Large Counts, unbiasedness, quadrupling n (10)
    u5_concepts = [
        ("clt-shape", "clt", 1450,
         "A population distribution is strongly skewed to the right. As sample size $n$ increases to 50, what happens to the sampling distribution of $\\bar{x}$?",
         "It becomes approximately Normal with mean $\\mu$ and smaller spread",
         ["It becomes strongly skewed to the left", "The population itself becomes Normal", "Its standard deviation increases by $\\sqrt{50}$"],
         "By the Central Limit Theorem, for large $n$ ($n \\ge 30$), the sampling distribution of $\\bar{x}$ is approximately Normal."),
        ("quad-n", "sampling-variability", 1500,
         "To cut the standard deviation of the sample mean $\\bar{x}$ in half, how must the sample size $n$ change?",
         "Multiply $n$ by 4", ["Multiply $n$ by 2", "Divide $n$ by 4", "Add 4 to $n$"],
         "Because $\\sigma_{\\bar{x}} = \\sigma / \\sqrt{n}$, halving the denominator requires quadrupling $n$."),
        ("ten-pct", "conditions", 1450,
         "Why do we check the 10% condition ($n \\le 0.10 N$) when sampling without replacement?",
         "To ensure the standard deviation formula for independent trials remains approximately valid",
         ["To guarantee the population is Normal", "To eliminate nonresponse bias", "To make the sample mean unbiased"],
         "When $n \\le 10\\%$ of the population, sampling without replacement behaves nearly like independent sampling."),
        ("large-counts", "conditions", 1450,
         "Which condition justifies using a Normal approximation for the sampling distribution of $\\hat{p}$?",
         "Both $np \\ge 10$ and $n(1 - p) \\ge 10$",
         ["$n \\ge 30$ regardless of $p$", "$p = 0.5$", "$n \\le 0.10 N$ alone"],
         "The Large Counts condition ($np \\ge 10$ and $n(1-p) \\ge 10$) ensures $\\hat{p}$ is approximately Normal."),
        ("unbiased", "estimators", 1400,
         "What does it mean for a statistic to be an unbiased estimator of a population parameter?",
         "The mean of its sampling distribution equals the true parameter value",
         ["Every single sample gives the exact parameter", "Its standard deviation is zero", "The sample was collected without bias"],
         "An estimator is unbiased if the center (mean) of its sampling distribution equals the target parameter."),
        ("pop-size", "sampling-variability", 1550,
         "Two SRSs of size $n = 1,000$ are taken: one from a town of 50,000 and one from a nation of 300,000,000. How do the standard deviations of $\\hat{p}$ compare (assuming equal $p$)?",
         "They are virtually identical because spread depends on $n$, not population size $N$",
         ["The national sample has much larger spread", "The town sample has 6,000 times smaller spread", "Neither can be computed"],
         "As long as $n \\le 0.10 N$, sampling variability depends on sample size $n$, not population size $N$."),
        ("diff-prop-mean", "sampling-proportion", 1500,
         "Independent samples are drawn from two populations with $p_1 = 0.62$ and $p_2 = 0.48$. What is the mean of the sampling distribution of $\\hat{p}_1 - \\hat{p}_2$?",
         "0.14", ["0.55", "1.10", "0.00"],
         "The mean of $\\hat{p}_1 - \\hat{p}_2$ is $p_1 - p_2 = 0.62 - 0.48 = 0.14$."),
        ("diff-mean-sd", "sampling-mean", 1600,
         "Independent samples of size $n_1 = 25$ ($\\sigma_1 = 15$) and $n_2 = 16$ ($\\sigma_2 = 16$) are taken. What is the standard deviation of $\\bar{x}_1 - \\bar{x}_2$?",
         "5", ["7", "1", "25"],
         "With $\\sigma_{\\bar{x}_1} = 15/5 = 3$ and $\\sigma_{\\bar{x}_2} = 16/4 = 4$, the combined SD is $\\sqrt{3^2 + 4^2} = 5$."),
        ("small-n-norm", "clt", 1500,
         "A sample of size $n = 8$ is drawn from a population that is already Normal. What is the shape of the sampling distribution of $\\bar{x}$?",
         "Exactly Normal",
         ["Skewed right because $n < 30$", "Uniform", "Unknown without $n \\ge 30$"],
         "If the parent population is Normal, $\\bar{x}$ is exactly Normal for ANY sample size $n$."),
        ("large-counts-min-n", "conditions", 1550,
         "If the true population proportion is $p = 0.05$, what is the smallest sample size $n$ that satisfies the Large Counts condition for $\\hat{p}$?",
         "200", ["100", "30", "20"],
         "We need $np \\ge 10$, so $0.05n \\ge 10 \\implies n \\ge 200$."),
    ]
    for slug, topic, elo, prompt, ans, dists, expl in u5_concepts:
        qs.append(q(f"stat-u5-{slug}", 5, topic, elo, prompt, ans, dists, expl))
    return qs


# ---------------------------------------------------------------------------
# Unit 6: Inference for Categorical Data: Proportions (33)
# ---------------------------------------------------------------------------
def build_unit6() -> list[dict]:
    qs: list[dict] = []
    # 6A. Margin of error & CI width / sample size for proportions (11)
    ci_cases = [
        (0.50, 0.04, 1350), (0.62, 0.03, 1350), (0.45, 0.05, 1400), (0.71, 0.06, 1400),
        (0.28, 0.04, 1450), (0.83, 0.02, 1450), (0.39, 0.07, 1500), (0.54, 0.035, 1500),
        (0.67, 0.045, 1550), (0.22, 0.025, 1550), (0.76, 0.055, 1600),
    ]
    for i, (ph, me, elo) in enumerate(ci_cases, 1):
        lo = round(ph - me, 4)
        hi = round(ph + me, 4)
        ans = f"({lo:g}, {hi:g})"
        d1 = f"({round(ph - 2 * me, 4):g}, {round(ph + 2 * me, 4):g})"
        d2 = f"({round(ph - me / 2, 4):g}, {round(ph + me / 2, 4):g})"
        d3 = f"({lo:g}, {round(ph + 2 * me, 4):g})"
        prompt = (
            f"A sample yields $\\hat{{p}} = {ph}$ with a margin of error of ${me}$ at the 95% confidence level. "
            f"What is the resulting 95% confidence interval for $p$?"
        )
        expl = f"The confidence interval is $\\hat{{p}} \\pm \\text{{ME}} = {ph} \\pm {me} = {ans}$."
        qs.append(q(f"stat-u6-ci-{i:02d}", 6, "confidence-intervals-prop", elo, prompt, ans, [d1, d2, d3], expl))

    # 6B. One-sample z-test statistic for proportions (10)
    ztest_cases = [
        (0.50, 0.60, 100, 1450), (0.50, 0.40, 100, 1450), (0.20, 0.28, 100, 1500), (0.80, 0.72, 100, 1500),
        (0.50, 0.55, 400, 1500), (0.50, 0.45, 400, 1550), (0.20, 0.24, 400, 1550), (0.80, 0.76, 400, 1600),
        (0.50, 0.65, 100, 1550), (0.50, 0.35, 100, 1600),
    ]
    for i, (p0, ph, n, elo) in enumerate(ztest_cases, 1):
        se0 = math.sqrt(p0 * (1 - p0) / n)
        z = (ph - p0) / se0
        z_s = f"{z:.2f}".rstrip("0").rstrip(".")
        d1 = f"{-z:.2f}".rstrip("0").rstrip(".")
        d2 = f"{(z / 2):.2f}".rstrip("0").rstrip(".")
        d3 = f"{(z * 2):.2f}".rstrip("0").rstrip(".")
        prompt = (
            f"To test $H_0: p = {p0}$ against $H_a: p \\ne {p0}$, a random sample of $n = {n}$ gives $\\hat{{p}} = {ph}$. "
            f"What is the test statistic $z$?"
        )
        expl = f"Using $p_0$ in the standard error: $\\text{{SE}}_0 = \\sqrt{{({p0})({1 - p0:g})/{n}}} = {se0:g}$, so $z = ({ph} - {p0}) / {se0:g} = {z_s}$."
        qs.append(q(f"stat-u6-ztest-{i:02d}", 6, "hypothesis-test-prop", elo, prompt, z_s, [d1, d2, d3], expl))

    # 6C. Confidence level, p-value, Type I/II errors, power, pooled p-hat (12)
    u6_concepts = [
        ("ci-interp", "confidence-intervals-prop", 1450,
         "A 95% confidence interval for the proportion of voters supporting a bill is (0.48, 0.56). Which interpretation is CORRECT?",
         "We are 95% confident that the interval from 0.48 to 0.56 captures the true population proportion",
         ["There is a 95% probability that the true proportion is in (0.48, 0.56)", "95% of voters support between 48% and 56% of the bill", "95% of future sample proportions will fall in (0.48, 0.56)"],
         "Confidence refers to the long-run capture rate of the method, not a probability on a fixed parameter."),
        ("conf-level-width", "confidence-intervals-prop", 1400,
         "Holding sample size $n$ fixed, what happens to the width of a confidence interval if the confidence level increases from 90% to 99%?",
         "The interval becomes wider because the critical value increases",
         ["The interval becomes narrower", "The width stays identical", "The sample proportion changes"],
         "Higher confidence requires a larger critical value $z^*$, increasing the margin of error and width."),
        ("pval-interp", "p-values", 1550,
         "A hypothesis test yields a $p$-value of 0.018. What does this $p$-value mean?",
         "Assuming $H_0$ is true, there is a 0.018 probability of observing a test statistic at least as extreme as the one found",
         ["There is a 0.018 probability that $H_0$ is true", "There is a 98.2% probability that the alternative hypothesis is true", "1.8% of the sample data were errors"],
         "A $p$-value is always a conditional probability computed assuming the null hypothesis is true."),
        ("type1", "errors-power", 1450,
         "In a quality test with $H_0: p = 0.05$ (acceptable defect rate) vs $H_a: p > 0.05$, what is a Type I error?",
         "Concluding the defect rate exceeds 0.05 when it is actually 0.05",
         ["Failing to detect that the defect rate exceeds 0.05", "Accepting $H_0$ when it is true", "Increasing the sample size unnecessarily"],
         "A Type I error is rejecting a true null hypothesis (false positive)."),
        ("type2", "errors-power", 1450,
         "In a drug safety test with $H_0: p = 0.02$ (safe side-effect rate) vs $H_a: p > 0.02$, what is a Type II error?",
         "Failing to reject $H_0$ when the true side-effect rate is actually greater than 0.02",
         ["Rejecting $H_0$ when the true rate is 0.02", "Using $\\alpha = 0.01$ instead of 0.05", "Computing a two-sided $p$-value"],
         "A Type II error is failing to reject a false null hypothesis (false negative)."),
        ("power-def", "errors-power", 1500,
         "What is the power of a significance test?",
         "The probability of correctly rejecting $H_0$ when a specific alternative value is true ($1 - \\beta$)",
         ["The probability of making a Type I error ($\\alpha$)", "The $p$-value of the test", "The confidence level $C$"],
         "Power equals $1 - \\beta$, the probability of detecting a real effect when it exists."),
        ("power-inc", "errors-power", 1550,
         "Which change ALWAYS increases the power of a hypothesis test without increasing the Type I error rate $\\alpha$?",
         "Increasing the sample size $n$",
         ["Decreasing $\\alpha$ from 0.05 to 0.01", "Decreasing the sample size $n$", "Switching from a one-sided to a two-sided test"],
         "Increasing $n$ shrinks sampling variability, reducing $\\beta$ and raising power while keeping $\\alpha$ fixed."),
        ("ci-test-link", "confidence-intervals-prop", 1500,
         "A 95% confidence interval for $p_1 - p_2$ is (0.03, 0.11). What is the decision for a two-sided test of $H_0: p_1 - p_2 = 0$ at $\\alpha = 0.05$?",
         "Reject $H_0$ because 0 is not inside the 95% confidence interval",
         ["Fail to reject $H_0$ because 0 is outside the interval", "Reject $H_0$ only if 0.5 is inside", "Cannot determine without $n$"],
         "Because 0 lies outside the 95% CI, $H_0: p_1 - p_2 = 0$ is rejected at the two-sided $\\alpha = 0.05$ level."),
        ("pooled-p", "two-sample-prop", 1550,
         "When performing a two-sample $z$-test for $H_0: p_1 = p_2$, why do we use the combined (pooled) proportion $\\hat{p}_c$ in the standard error?",
         "Because $H_0$ assumes both populations share a single common proportion $p$",
         ["Because confidence intervals always use pooled proportions", "To make the $p$-value larger", "Because $n_1$ must equal $n_2$"],
         "Under $H_0: p_1 = p_2$, pooling combines both samples to best estimate the assumed common proportion."),
        ("conservative-p", "sample-size", 1500,
         "When planning sample size $n$ for a proportion confidence interval with no prior estimate of $p$, why is $p^* = 0.5$ used?",
         "It maximizes p(1 - p), guaranteeing the margin of error will not exceed the target",
         ["It minimizes the required sample size", "It makes the critical value equal to 1", "It guarantees $p = 0.5$ in the population"],
         "Since $p(1-p) \\le 0.25$ with equality at $p = 0.5$, using $0.5$ yields a conservative upper bound on $n$."),
        ("alpha-beta", "errors-power", 1500,
         "Holding sample size $n$ fixed, what happens to the probability of a Type II error ($\\beta$) if you lower $\\alpha$ from 0.05 to 0.01?",
         "$\\beta$ increases (and power decreases)",
         ["$\\beta$ decreases (and power increases)", "$\\beta$ stays unchanged", "$\\beta$ becomes zero"],
         "Lowering $\\alpha$ makes rejecting $H_0$ harder, which increases the chance of missing a true effect ($\\beta$)."),
        ("fail-reject", "hypothesis-test-prop", 1400,
         "A significance test produces $p$-value $= 0.14$ at $\\alpha = 0.05$. Which conclusion is stated properly?",
         "Fail to reject $H_0$; there is not convincing evidence for the alternative hypothesis",
         ["Accept $H_0$; we have proved $H_0$ is true", "Reject $H_0$; there is convincing evidence for the alternative hypothesis", "The probability that $H_0$ is true is 14%"],
         "We never 'prove' or 'accept' $H_0$; when $p\\text{-value} > \\alpha$, we fail to reject $H_0$."),
    ]
    for slug, topic, elo, prompt, ans, dists, expl in u6_concepts:
        qs.append(q(f"stat-u6-{slug}", 6, topic, elo, prompt, ans, dists, expl))
    return qs


# ---------------------------------------------------------------------------
# Unit 7: Inference for Quantitative Data: Means (33)
# ---------------------------------------------------------------------------
def build_unit7() -> list[dict]:
    qs: list[dict] = []
    # 7A. One-sample t-test statistic (12)
    t_cases = [
        (50, 56, 12, 16, 1400), (100, 92, 20, 25, 1400), (70, 79, 18, 36, 1450), (40, 34, 14, 49, 1450),
        (200, 212, 32, 64, 1500), (85, 76, 27, 81, 1500), (120, 129, 30, 100, 1550), (60, 52, 24, 36, 1550),
        (90, 105, 40, 64, 1600), (150, 138, 36, 81, 1600), (300, 315, 50, 100, 1650), (45, 51, 15, 25, 1500),
    ]
    for i, (mu0, xbar, sx, n, elo) in enumerate(t_cases, 1):
        se = sx / math.sqrt(n)
        t_val = (xbar - mu0) / se
        t_s = f"{t_val:.2f}".rstrip("0").rstrip(".")
        d1 = f"{-t_val:.2f}".rstrip("0").rstrip(".")
        d2 = f"{(xbar - mu0) / sx:.2f}".rstrip("0").rstrip(".")
        d3 = f"{t_val * 2:.2f}".rstrip("0").rstrip(".")
        prompt = (
            f"A random sample of size $n = {n}$ has mean $\\bar{{x}} = {xbar}$ and standard deviation $s_x = {sx}$. "
            f"What is the one-sample $t$ test statistic for testing $H_0: \\mu = {mu0}$?"
        )
        expl = f"With $\\text{{SE}} = {sx} / \\sqrt{{{n}}} = {se:g}$, the test statistic is $t = ({xbar} - {mu0}) / {se:g} = {t_s}$ with $\\text{{df}} = {n - 1}$."
        qs.append(q(f"stat-u7-tstat-{i:02d}", 7, "t-test-means", elo, prompt, t_s, [d1, d2, d3], expl))

    # 7B. Paired t-test vs Two-sample t-test & t-distribution properties (11)
    u7_concepts = [
        ("why-t", "t-distribution", 1400,
         "Why do we use a $t$-distribution instead of a Normal ($z$) distribution for inference about a population mean $\\mu$?",
         "Because $\\sigma$ is unknown and estimating it with the sample SD introduces extra variability",
         ["Because sample means are always skewed", "Because $n$ is always less than 30", "Because the sample mean is a biased estimator"],
         "Replacing $\\sigma$ with the sample statistic $s_x$ adds uncertainty, producing heavier tails modeled by $t$."),
        ("t-vs-z", "t-distribution", 1450,
         "How does a $t$-distribution with $\\text{df} = 5$ compare to the standard Normal $z$-distribution?",
         "Both are symmetric and centered at 0, but the $t$-distribution has heavier tails",
         ["The $t$-distribution is skewed right", "The $t$-distribution has thinner tails", "The $t$-distribution is centered at 5"],
         "Small-df $t$-distributions have more area in the tails; as $\\text{df} \\to \\infty$, $t$ approaches $N(0, 1)$."),
        ("paired-id", "paired-vs-two-sample", 1500,
         "Twelve patients have their blood pressure measured before and after taking a new medication. Which inference procedure is appropriate?",
         "A matched-pairs (one-sample) $t$-procedure on the differences",
         ["A two-sample $t$-procedure for independent means", "A two-sample $z$-test for proportions", "A chi-square test of homogeneity"],
         "Before-and-after measurements on the same subjects are dependent pairs, requiring a paired $t$-test on differences."),
        ("indep-id", "paired-vs-two-sample", 1500,
         "Forty volunteers are randomly split into 20 who drink coffee and 20 who drink water, and reaction times are compared. Which procedure is appropriate?",
         "A two-sample t-procedure for a difference in means",
         ["A matched-pairs $t$-test", "A one-sample $z$-test", "A chi-square goodness-of-fit test"],
         "Randomly assigning subjects to two separate groups yields independent samples, requiring a two-sample $t$-procedure."),
        ("small-n-check", "conditions-means", 1500,
         "For a one-sample $t$-interval with $n = 12$, what must a dotplot or boxplot of the sample data show to satisfy the Normal/Large Sample condition?",
         "No strong skewness and no outliers",
         ["Exact symmetry with zero variance", "At least 10 successes and 10 failures", "A sample mean greater than 30"],
         "When $n < 15$, $t$-procedures require sample data with no strong skewness or outliers."),
        ("df-one", "t-distribution", 1350,
         "What are the degrees of freedom for a one-sample $t$-interval constructed from $n = 28$ observations?",
         "27", ["28", "26", "29"],
         "For a one-sample $t$-procedure, $\\text{df} = n - 1 = 28 - 1 = 27$."),
        ("df-two-cons", "two-sample-means", 1550,
         "Using the conservative degrees-of-freedom rule for a two-sample $t$-test with $n_1 = 18$ and $n_2 = 25$, what is $\\text{df}$?",
         "17", ["41", "24", "43"],
         "The conservative rule uses $\\min(n_1 - 1, n_2 - 1) = \\min(17, 24) = 17$."),
        ("pool-means", "two-sample-means", 1550,
         "In AP Statistics, should you pool the sample variances in a two-sample $t$-test for means?",
         "No, because assuming equal population variances is rarely justified and unpooled Welch's $t$ is safer",
         ["Yes, always pool whenever $n_1 = n_2$", "Yes, pooling is required whenever $n < 30$", "Yes, pooling doubles the degrees of freedom"],
         "AP Statistics recommends NOT pooling two-sample $t$-procedures unless equal population variances are known."),
        ("paired-df", "paired-vs-two-sample", 1500,
         "In a matched-pairs experiment with 15 pairs (30 total measurements), what are the degrees of freedom for the paired $t$-test?",
         "14", ["29", "28", "15"],
         "A paired $t$-test analyzes the $n = 15$ differences, giving $\\text{df} = 15 - 1 = 14$."),
        ("ci-zero-mean", "two-sample-means", 1450,
         "A 95% confidence interval for $\\mu_A - \\mu_B$ is $(-1.8, 4.2)$. What does this imply about $H_0: \\mu_A = \\mu_B$ at $\\alpha = 0.05$?",
         "Fail to reject $H_0$ because 0 is a plausible value inside the interval",
         ["Reject $H_0$ because 4.2 is positive", "Reject $H_0$ because $-1.8$ is negative", "Prove that the two population means are equal"],
         "Since 0 falls inside the 95% confidence interval, there is not convincing evidence of a difference at $\\alpha = 0.05$."),
        ("t-crit-inc", "t-distribution", 1500,
         "As sample size $n$ increases from 10 to 50 at 95% confidence, what happens to the critical value $t^*$?",
         "It decreases toward 1.96",
         ["It increases toward infinity", "It stays constant at 1.96", "It drops to 0"],
         "Larger degrees of freedom reduce tail weight, so $t^*$ shrinks toward the Normal critical value $z^* = 1.96$."),
    ]
    for slug, topic, elo, prompt, ans, dists, expl in u7_concepts:
        qs.append(q(f"stat-u7-{slug}", 7, topic, elo, prompt, ans, dists, expl))

    # 7C. Two-sample t-test SE calculations (10)
    se2_cases = [
        (6, 9, 8, 16, 1500), (12, 16, 16, 16, 1500), (15, 25, 20, 25, 1550), (18, 36, 24, 36, 1550),
        (10, 4, 24, 4, 1600), (21, 49, 28, 49, 1600), (24, 64, 32, 64, 1600), (27, 81, 36, 81, 1650),
        (30, 100, 40, 100, 1550), (9, 9, 12, 9, 1500),
    ]
    for i, (s1, n1, s2, n2, elo) in enumerate(se2_cases, 1):
        se = math.sqrt((s1**2) / n1 + (s2**2) / n2)
        se_s = f"{se:.2f}".rstrip("0").rstrip(".")
        d1 = f"{(s1 / math.sqrt(n1) + s2 / math.sqrt(n2)):.2f}".rstrip("0").rstrip(".")
        d2 = f"{((s1**2) / n1 + (s2**2) / n2):.2f}".rstrip("0").rstrip(".")
        d3 = f"{abs(s1 / math.sqrt(n1) - s2 / math.sqrt(n2)):.2f}".rstrip("0").rstrip(".")
        prompt = (
            f"Two independent random samples have $s_1 = {s1}, n_1 = {n1}$ and $s_2 = {s2}, n_2 = {n2}$. "
            f"What is the standard error of $\\bar{{x}}_1 - \\bar{{x}}_2$?"
        )
        expl = f"The two-sample standard error is $\\sqrt{{s_1^2/n_1 + s_2^2/n_2}} = \\sqrt{{{s1}^2/{n1} + {s2}^2/{n2}}} = {se_s}$."
        qs.append(q(f"stat-u7-se2-{i:02d}", 7, "two-sample-means", elo, prompt, se_s, [d1, d2, d3], expl))
    return qs


# ---------------------------------------------------------------------------
# Unit 8: Inference for Categorical Data: Chi-Square (33)
# ---------------------------------------------------------------------------
def build_unit8() -> list[dict]:
    qs: list[dict] = []
    # 8A. Expected counts in two-way tables (11)
    exp_cases = [
        (40, 50, 200, 1350), (60, 80, 240, 1400), (30, 70, 100, 1400), (90, 40, 180, 1450),
        (50, 60, 150, 1450), (80, 75, 300, 1500), (45, 80, 200, 1500), (120, 50, 400, 1550),
        (70, 90, 210, 1550), (55, 40, 220, 1600), (100, 65, 250, 1600),
    ]
    for i, (rt, ct, gt, elo) in enumerate(exp_cases, 1):
        ec = (rt * ct) / gt
        ec_s = f"{ec:.2f}".rstrip("0").rstrip(".")
        d1 = f"{(rt + ct) / 2:.2f}".rstrip("0").rstrip(".")
        d2 = f"{(rt * ct) / (gt * 2):.2f}".rstrip("0").rstrip(".")
        d3 = f"{(gt / 4):.2f}".rstrip("0").rstrip(".")
        if d3 == ec_s:
            d3 = f"{ec + 5:.2f}".rstrip("0").rstrip(".")
        prompt = (
            f"In a two-way table with grand total {gt}, a cell lies in a row with total {rt} and a column with total {ct}. "
            f"What is the expected count for this cell under $H_0$?"
        )
        expl = f"Expected count equals $(\\text{{row total}} \\times \\text{{column total}}) / \\text{{grand total}} = ({rt} \\times {ct}) / {gt} = {ec_s}$."
        qs.append(q(f"stat-u8-exp-{i:02d}", 8, "chi-square-expected", elo, prompt, ec_s, [d1, d2, d3], expl))

    # 8B. Chi-square cell contribution (O - E)^2 / E (11)
    contrib_cases = [
        (25, 20, 1400), (12, 20, 1400), (30, 25, 1450), (15, 25, 1450),
        (48, 40, 1500), (18, 10, 1500), (22, 16, 1550), (35, 25, 1550),
        (14, 20, 1500), (60, 50, 1550), (9, 15, 1600),
    ]
    for i, (obs, exp_v, elo) in enumerate(contrib_cases, 1):
        c = ((obs - exp_v) ** 2) / exp_v
        c_s = f"{c:.2f}".rstrip("0").rstrip(".")
        d1 = f"{abs(obs - exp_v) / exp_v:.2f}".rstrip("0").rstrip(".")
        d2 = f"{((obs - exp_v) ** 2) / obs:.2f}".rstrip("0").rstrip(".")
        d3 = f"{((obs - exp_v) ** 2):.2f}".rstrip("0").rstrip(".")
        prompt = (
            f"In a chi-square test, one category has an observed count of $O = {obs}$ and an expected count of $E = {exp_v}$. "
            f"What is this cell's contribution to the $\\chi^2$ test statistic?"
        )
        expl = f"The cell contribution is $(O - E)^2 / E = ({obs} - {exp_v})^2 / {exp_v} = {(obs - exp_v)**2} / {exp_v} = {c_s}$."
        qs.append(q(f"stat-u8-contrib-{i:02d}", 8, "chi-square-statistic", elo, prompt, c_s, [d1, d2, d3], expl))

    # 8C. GOF vs Homogeneity vs Independence, df, conditions (11)
    u8_concepts = [
        ("gof-df", "chi-square-gof", 1400,
         "A chi-square goodness-of-fit test checks whether a 6-sided die is fair using 120 rolls. What are the degrees of freedom?",
         "5", ["6", "119", "114"],
         "For a goodness-of-fit test with $k$ categories, $\\text{df} = k - 1 = 6 - 1 = 5$."),
        ("twoway-df", "chi-square-two-way", 1450,
         "A two-way table has 4 rows and 5 columns. What are the degrees of freedom for a chi-square test of independence?",
         "12", ["20", "19", "9"],
         "For a two-way table, $\\text{df} = (r - 1)(c - 1) = (4 - 1)(5 - 1) = 12$."),
        ("homog-id", "chi-square-choice", 1550,
         "Separate random samples of 100 students from each of 3 high schools are asked their favorite lunch item. Which chi-square test is appropriate?",
         "Chi-square test for homogeneity",
         ["Chi-square test for independence", "Chi-square goodness-of-fit test", "Two-sample $t$-test"],
         "Comparing the distribution of one categorical variable across multiple independent populations uses a test for homogeneity."),
        ("indep-id", "chi-square-choice", 1550,
         "A single random sample of 400 adults is classified by both Education Level and Political Party. Which chi-square test is appropriate?",
         "Chi-square test for independence",
         ["Chi-square test for homogeneity", "Chi-square goodness-of-fit test", "Paired $t$-test"],
         "Testing for an association between two categorical variables in ONE random sample uses a test for independence."),
        ("gof-id", "chi-square-choice", 1450,
         "A candy company claims its bags contain 20% red, 30% blue, and 50% green pieces. You open one random bag and count colors. Which test applies?",
         "Chi-square goodness-of-fit test",
         ["Chi-square test for homogeneity", "Chi-square test for independence", "One-sample $z$-test for $p$"],
         "Comparing one categorical variable's observed counts against a claimed distribution uses goodness-of-fit."),
        ("large-counts-chi", "chi-square-conditions", 1450,
         "What is the Large Counts condition for all three AP Statistics chi-square tests?",
         "All EXPECTED counts must be at least 5",
         ["All OBSERVED counts must be at least 5", "The total sample size must be at least 30", "All expected counts must be at least 10"],
         "Chi-square inference requires every expected cell count to be $\\ge 5$ (not observed counts)."),
        ("chi-tail", "chi-square-properties", 1450,
         "Why are chi-square significance tests in AP Statistics always upper-tailed (right-tailed)?",
         "Larger $\\chi^2$ values always represent greater discrepancy between observed and expected counts",
         ["Because $\\chi^2$ can be negative", "Because $\\chi^2$ is symmetric around 0", "Because expected counts are always larger than observed counts"],
         "Since $(O - E)^2 / E \\ge 0$, any departure from $H_0$ in either direction pushes $\\chi^2$ into the right tail."),
        ("chi-shape", "chi-square-properties", 1400,
         "What is the shape of a chi-square distribution with small degrees of freedom (such as $\\text{df} = 3$)?",
         "Right-skewed and taking only non-negative values",
         ["Symmetric and bell-shaped", "Left-skewed", "Uniform on $[0, 1]$"],
         "Chi-square distributions start at 0 and are right-skewed, becoming more symmetric as $\\text{df}$ increases."),
        ("chi-max-contrib", "chi-square-statistic", 1550,
         "After rejecting $H_0$ in a chi-square test, how do you identify which category contributed most to the result?",
         "Find the cell with the largest $(O - E)^2 / E$ component",
         ["Find the cell with the largest observed count $O$", "Find the cell with the smallest expected count $E$", "Compute the mean of all observed counts"],
         "Follow-up analysis inspects the individual $(O - E)^2 / E$ components to see where the biggest relative discrepancy occurred."),
        ("chi-zero", "chi-square-statistic", 1400,
         "When does a chi-square test statistic equal 0?",
         "When every observed count exactly equals its expected count",
         ["When $p\\text{-value} = 0$", "When the sample size is 5", "When $H_0$ is rejected"],
         "If $O = E$ in every cell, every term $(O - E)^2 / E$ is 0, so $\\chi^2 = 0$."),
        ("chi-pct-trap", "chi-square-conditions", 1550,
         "A student runs a chi-square test using percentages instead of raw counts. Why is this invalid?",
         "Chi-square statistics depend on raw counts; scaling to percentages alters the test statistic and $p$-value",
         ["Percentages cannot be squared", "Expected percentages are always 50%", "Degrees of freedom become negative"],
         "Chi-square tests require raw frequency counts because $(O - E)^2 / E$ scales linearly with sample size $n$."),
    ]
    for slug, topic, elo, prompt, ans, dists, expl in u8_concepts:
        qs.append(q(f"stat-u8-{slug}", 8, topic, elo, prompt, ans, dists, expl))
    return qs


# ---------------------------------------------------------------------------
# Unit 9: Inference for Quantitative Data: Slopes (33)
# ---------------------------------------------------------------------------
def build_unit9() -> list[dict]:
    qs: list[dict] = []
    # 9A. t-test statistic for slope: t = b / SE_b (11)
    tslope_cases = [
        (2.4, 0.8, 22, 1400), (-3.5, 0.7, 18, 1450), (1.8, 0.6, 30, 1450), (4.5, 1.5, 25, 1500),
        (-2.2, 0.5, 20, 1500), (0.9, 0.3, 40, 1500), (6.4, 1.6, 15, 1550), (-1.5, 0.25, 28, 1550),
        (3.6, 0.9, 32, 1600), (-4.8, 1.2, 16, 1600), (2.75, 0.5, 24, 1650),
    ]
    for i, (b, seb, n, elo) in enumerate(tslope_cases, 1):
        t_v = b / seb
        t_s = f"{t_v:.2f}".rstrip("0").rstrip(".")
        d1 = f"{-t_v:.2f}".rstrip("0").rstrip(".")
        d2 = f"{(seb / b):.2f}".rstrip("0").rstrip(".")
        d3 = f"{(b * seb):.2f}".rstrip("0").rstrip(".")
        prompt = (
            f"Regression output from $n = {n}$ data pairs gives sample slope $b = {b}$ and standard error $\\text{{SE}}_b = {seb}$. "
            f"What is the $t$ test statistic for testing $H_0: \\beta = 0$?"
        )
        expl = f"For regression slope inference, $t = (b - 0) / \\text{{SE}}_b = {b} / {seb} = {t_s}$ with $\\text{{df}} = n - 2 = {n - 2}$."
        qs.append(q(f"stat-u9-tslope-{i:02d}", 9, "slope-t-test", elo, prompt, t_s, [d1, d2, d3], expl))

    # 9B. Confidence interval for slope: b +/- t* SE_b (11)
    cislope_cases = [
        (3.0, 2.0, 0.5, 1450), (5.2, 2.1, 0.4, 1500), (-2.5, 2.0, 0.6, 1500), (1.4, 2.2, 0.25, 1550),
        (8.0, 2.0, 1.2, 1550), (-4.0, 2.5, 0.4, 1600), (0.75, 2.0, 0.15, 1550), (6.5, 2.1, 0.5, 1600),
        (-1.2, 2.0, 0.3, 1500), (4.4, 2.2, 0.5, 1600), (2.8, 2.5, 0.2, 1650),
    ]
    for i, (b, tstar, seb, elo) in enumerate(cislope_cases, 1):
        me = round(tstar * seb, 4)
        lo = round(b - me, 4)
        hi = round(b + me, 4)
        ans = f"({lo:g}, {hi:g})"
        d1 = f"({round(b - seb, 4):g}, {round(b + seb, 4):g})"
        d2 = f"({round(b - 2 * me, 4):g}, {round(b + 2 * me, 4):g})"
        d3 = f"({round(b - 1.5 * me, 4):g}, {round(b + 1.5 * me, 4):g})"
        prompt = (
            f"A linear regression gives sample slope $b = {b}$ and $\\text{{SE}}_b = {seb}$. "
            f"Using critical value $t^* = {tstar}$, what is the confidence interval for the true slope $\\beta$?"
        )
        expl = f"The margin of error is $t^* \\cdot \\text{{SE}}_b = ({tstar})({seb}) = {me:g}$, giving ${b} \\pm {me:g} = {ans}$."
        qs.append(q(f"stat-u9-cislope-{i:02d}", 9, "slope-ci", elo, prompt, ans, [d1, d2, d3], expl))

    # 9C. LINER conditions, df = n - 2, interpreting beta and SE_b (11)
    u9_concepts = [
        ("df-n2", "slope-inference", 1400,
         "A linear regression is fit to $n = 24$ ordered pairs $(x, y)$. What are the degrees of freedom for a $t$-interval for the slope $\\beta$?",
         "22", ["23", "24", "21"],
         "Inference for regression slope uses $\\text{df} = n - 2 = 24 - 2 = 22$ because two parameters (intercept and slope) are estimated."),
        ("liner-l", "liner-conditions", 1450,
         "How do you check the Linearity condition (the L in LINER) for regression slope inference?",
         "Inspect the scatterplot and residual plot for a linear pattern with no curved pattern in the residuals",
         ["Verify that $n \\ge 30$", "Check that $r^2 > 0.90$", "Verify that the $y$-intercept is positive"],
         "A random scatter of residuals around 0 with no curve supports the Linearity condition."),
        ("liner-e", "liner-conditions", 1500,
         "A residual plot shows residuals tightly clustered near 0 for small $x$, but fanning out widely for large $x$. Which LINER condition is violated?",
         "Equal standard deviation (constant variance of $y$ across all $x$)",
         ["Randomness", "Independence", "Degrees of freedom"],
         "A fan-shaped residual plot indicates non-constant variance, violating the Equal SD condition."),
        ("liner-n", "liner-conditions", 1500,
         "How do you check the Normal condition (the N in LINER) for regression slope inference?",
         "Inspect a histogram, dotplot, or Normal probability plot of the RESIDUALS for strong skewness or outliers",
         ["Check that the $x$-values are Normal", "Check that the $y$-values are uniformly distributed", "Verify that $np \\ge 10$"],
         "Slope inference requires the distribution of $y$ at each $x$ (checked via residuals) to be approximately Normal."),
        ("beta-param", "slope-inference", 1450,
         "In regression inference, what parameter does $\\beta$ (beta) represent?",
         "The true slope of the population regression line",
         ["The sample slope $b$", "The probability of a Type II error", "The sample correlation $r$"],
         "In Unit 9, $\\beta$ denotes the population regression slope estimated by the sample slope $b$."),
        ("seb-interp", "slope-inference", 1550,
         "Computer output reports $\\text{SE}_b = 0.35$ for predicting test score from hours studied. How is $\\text{SE}_b$ interpreted?",
         "In repeated samples of the same size, the sample slope $b$ typically varies from the true slope $\\beta$ by about 0.35 points per hour",
         ["The residuals have a standard deviation of 0.35", "The true slope is 0.35", "35% of the variation in score is explained"],
         "The standard error of the slope estimates the typical sampling variability of $b$ around $\\beta$."),
        ("ci-beta-zero", "slope-ci", 1500,
         "A 95% confidence interval for the population slope $\\beta$ is $(0.42, 1.18)$. What does this tell us about a linear relationship between $x$ and $y$?",
         "There is convincing evidence at $\\alpha = 0.05$ of a positive linear relationship because 0 is not in the interval",
         ["There is no linear relationship because 1 is in the interval", "The correlation must be 0.42", "We fail to reject $H_0: \\beta = 0$"],
         "Because the entire 95% CI lies above 0, we reject $H_0: \\beta = 0$ at $\\alpha = 0.05$."),
        ("onesided-p", "slope-t-test", 1550,
         "Computer regression output reports $b = 1.9$, $t = 2.15$, and a two-sided $p$-value of 0.044. What is the $p$-value for testing $H_a: \\beta > 0$?",
         "0.022", ["0.088", "0.044", "0.978"],
         "Since $b > 0$ matches the direction of $H_a: \\beta > 0$, the one-sided $p$-value is half the two-sided $p$-value: $0.044 / 2 = 0.022$."),
        ("slope-vs-r", "slope-inference", 1550,
         "Testing $H_0: \\beta = 0$ in simple linear regression is mathematically equivalent to testing which hypothesis about population correlation $\\rho$?",
         "$H_0: \\rho = 0$",
         ["$H_0: \\rho = 1$", "$H_0: \\rho = 0.5$", "The two population means are equal"],
         "Because $\\beta = \\rho (\\sigma_y / \\sigma_x)$, $\\beta = 0$ if and only if $\\rho = 0$."),
        ("read-output-row", "slope-t-test", 1500,
         "In standard regression computer output, there are two rows: 'Constant' and the explanatory variable (e.g., 'Hours'). Which row gives $b$, $\\text{SE}_b$, and $t$ for slope inference?",
         "The explanatory variable row ('Hours')",
         ["The 'Constant' row", "The sum of both rows", "The $R$-squared row"],
         "The 'Constant' row is the $y$-intercept; slope inference always uses the explanatory variable's row."),
        ("s-vs-seb", "slope-inference", 1600,
         "What is the difference between $s$ and $\\text{SE}_b$ in regression output?",
         "$s$ is the typical prediction error (residual SD), while SE of b is the estimated sampling variability of the slope $b$",
         ["They are always equal", "$s$ is for the $y$-intercept and SE of b is for $R^2$", "SE of b is always larger than $s$"],
         "$s$ measures vertical scatter of points around the line; $\\text{SE}_b$ measures how much the slope $b$ varies across samples."),
    ]
    for slug, topic, elo, prompt, ans, dists, expl in u9_concepts:
        qs.append(q(f"stat-u9-{slug}", 9, topic, elo, prompt, ans, dists, expl))
    return qs


def main() -> None:
    questions = (
        build_unit1() + build_unit2() + build_unit3() + build_unit4() + build_unit5()
        + build_unit6() + build_unit7() + build_unit8() + build_unit9()
    )
    validate_batch(questions, expected_count=300, expected_units=9, min_hard=280)
    write_seed_sql(
        OUT,
        "Seed 300 verified, CED-aligned AP Statistics questions across all 9 units (mostly hard, Elo 1300-1650).",
        questions,
    )


if __name__ == "__main__":
    main()
