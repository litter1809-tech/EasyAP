"""Generate and validate 300 original AP English Language & Composition questions across all 9 CED units."""

from __future__ import annotations

import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from seed_lib import make_mcq, validate_batch, write_seed_sql

SLUG = "ap-english-lang"
OUT_SQL = SCRIPT_DIR.parent / "supabase" / "migrations" / "20261213162000_seed_ap_english_lang_300.sql"

COURSE_INSERT_SQL = """-- Add AP English Language and Composition to public.courses (9 CED units).
INSERT INTO public.courses
    (slug, title, category, exam_date, has_desmos, has_formula_sheet, unit_titles)
VALUES
    ('ap-english-lang', 'AP English Language and Composition', 'English', 'May 2027', FALSE, FALSE,
     '{"1":"Rhetorical Situation: Reading & Claims","2":"Rhetorical Situation: Audience & Evidence","3":"Claims, Evidence, and Line of Reasoning","4":"Methods of Development & Organization","5":"Line of Reasoning & Word Choice","6":"Claims, Evidence, and Rhetorical Style","7":"Complexity, Qualification, and Modifiers","8":"Stylistic Choices, Tone, and Comparisons","9":"Counterarguments, Rebuttals, and Synthesis"}'::jsonb)
ON CONFLICT (slug) DO UPDATE SET
    title = EXCLUDED.title,
    category = EXCLUDED.category,
    exam_date = EXCLUDED.exam_date,
    has_desmos = EXCLUDED.has_desmos,
    has_formula_sheet = EXCLUDED.has_formula_sheet,
    unit_titles = EXCLUDED.unit_titles;

"""


def q(sk: str, u: int, topic: str, elo: int, prompt: str, ans: str, dists: list[str], expl: str) -> dict:
    return make_mcq(SLUG, sk, u, topic, elo, prompt, ans, dists, expl, qtype="stimulus_mcq", sympy_verified=False)


# 12 diverse original rhetorical contexts used to craft distinct, authentic AP Lang items
DOMAINS = [
    ("urban tree canopies", "city planners", "heat-island mitigation", "planting native shade trees", "short-term paving budgets", "municipal zoning boards"),
    ("open-source textbooks", "university trustees", "rising tuition burdens", "adopting peer-reviewed digital editions", "legacy publisher contracts", "faculty senates"),
    ("passenger rail expansion", "state legislators", "highway congestion", "funding regional rail corridors", "immediate asphalt resurfacing", "commuter coalitions"),
    ("antibiotic stewardship", "hospital administrators", "antimicrobial resistance", "requiring diagnostic confirmation before prescribing", "rapid outpatient turnover", "public health agencies"),
    ("dark-sky lighting ordinances", "town councils", "nocturnal ecosystem disruption", "shielding downward LED streetlights", "unshielded high-glare floodlights", "local astronomers"),
    ("coastal wetland restoration", "insurance regulators", "storm-surge flooding", "rebuilding tidal salt marshes", "constructing concrete seawalls", "coastal homeowners"),
    ("right-to-repair laws", "consumer advocates", "electronic waste", "mandating accessible replacement parts", "proprietary diagnostic locks", "independent repair shops"),
    ("civic data literacy", "school boards", "algorithmic misinformation", "teaching statistical source verification", "rote test-prep drills", "high school journalists"),
    ("adaptive reuse of mills", "preservation committees", "historic neighborhood loss", "converting vacant factories into mixed housing", "demolition for surface parking", "architectural historians"),
    ("geothermal district heating", "utility commissioners", "winter grid volatility", "tapping closed-loop subterranean heat", "expanding peaker gas plants", "industrial engineers"),
    ("library digital lending", "county supervisors", "rural broadband gaps", "negotiating perpetual e-book licenses", "expiring metered-access leases", "public librarians"),
    ("pollinator highway corridors", "transportation departments", "declining insect biodiversity", "seeding native wildflowers along medians", "weekly chemical mowing", "agricultural researchers"),
]

# ---------------------------------------------------------------------------
# Unit 1: Rhetorical Situation: Reading & Claims (34 questions)
# ---------------------------------------------------------------------------
def build_unit1() -> list[dict]:
    qs: list[dict] = []
    for i, (subj, aud, exigence, policy, rival, allies) in enumerate(DOMAINS, 1):
        # 1A. Identifying Exigence (12)
        prompt = (
            f"Read the excerpt below:\n\n"
            f"> \"For a decade, {aud} treated {subj} as an aesthetic luxury rather than core infrastructure. "
            f"Yet last summer's record spikes in {exigence} have made delay untenable. "
            f"If we continue prioritizing {rival} over {policy}, we will pay twice as much in emergency repairs.\"\n\n"
            f"Which statement best identifies the exigence that motivates the speaker's argument?"
        )
        ans = f"Recent, escalating harm from {exigence} that makes inaction costly"
        dists = [
            f"A long-standing aesthetic preference held by {allies}",
            f"A desire to praise {aud} for past investments in {rival}",
            f"An academic debate over how to define {subj} in textbooks",
        ]
        expl = (
            f"Exigence is the urgent problem or event that compels a speaker to write now. "
            f"The speaker explicitly points to recent spikes in {exigence} as the trigger making delay untenable."
        )
        qs.append(q(f"lang-u1-exigence-{i:02d}", 1, "rhetorical-situation", 1350 + (i % 4) * 50, prompt, ans, dists, expl))

        # 1B. Identifying Defensible Claim vs Summary (12)
        prompt2 = (
            f"A writer is drafting an op-ed for {aud} arguing in favor of {policy} to address {exigence}. "
            f"Which sentence serves as the most defensible, nuanced thesis claim?"
        )
        ans2 = f"Although {policy} requires upfront coordination, it reduces {exigence} more reliably than {rival}."
        dists2 = [
            f"Many people in different cities have recently discussed {subj} and {exigence}.",
            f"Everyone who supports {rival} ignores basic facts and wants {exigence} to worsen.",
            f"{subj.capitalize()} is a topic that involves {aud}, {allies}, and annual budgets.",
        ]
        expl2 = (
            "A strong AP Lang thesis takes a clear, arguable stance while acknowledging complexity or trade-offs. "
            "The correct choice pairs a concession ('upfront coordination') with a comparative, defensible claim rather than mere summary or caricature."
        )
        qs.append(q(f"lang-u1-claim-{i:02d}", 1, "defensible-claims", 1400 + (i % 4) * 50, prompt2, ans2, dists2, expl2))

    # 1C. Speaker's Persona & Purpose (10)
    for i, (subj, aud, exigence, policy, rival, allies) in enumerate(DOMAINS[:10], 1):
        prompt3 = (
            f"Read the excerpt below:\n\n"
            f"> \"Having audited twelve municipal budgets over twenty years, I share {aud}'s skepticism of sweeping mandates. "
            f"Still, the ledger is unambiguous: {policy} lowers long-term costs tied to {exigence} far more than {rival}.\"\n\n"
            f"How does the speaker establish credibility (ethos) in the opening sentence?"
        )
        ans3 = "By citing relevant fiscal experience and aligning with the audience's caution before advancing the claim"
        dists3 = [
            f"By dismissing {aud}'s concerns as outdated and emotionally driven",
            f"By appealing exclusively to the moral authority of {allies}",
            f"By promising that {policy} will eliminate all budgetary trade-offs",
        ]
        expl3 = (
            f"Effective ethos bridges speaker expertise with the audience's existing values. "
            f"Citing twenty years of budget audits and acknowledging skepticism builds common ground with {aud} before presenting the claim."
        )
        qs.append(q(f"lang-u1-ethos-{i:02d}", 1, "speaker-ethos", 1450 + (i % 4) * 50, prompt3, ans3, dists3, expl3))
    return qs


# ---------------------------------------------------------------------------
# Unit 2: Rhetorical Situation: Audience & Evidence (33 questions)
# ---------------------------------------------------------------------------
def build_unit2() -> list[dict]:
    qs: list[dict] = []
    for i, (subj, aud, exigence, policy, rival, allies) in enumerate(DOMAINS, 1):
        # 2A. Tailoring Evidence to a Skeptical Audience (12)
        prompt = (
            f"A writer wants to persuade cost-conscious {aud} to fund {policy} rather than {rival}. "
            f"Which piece of evidence would be most rhetorically effective for this specific audience?"
        )
        ans = f"A ten-year municipal audit comparing maintenance costs of {policy} against emergency spending on {exigence}"
        dists = [
            f"A personal poem celebrating the visual beauty of {subj}",
            f"An unverified social media poll showing general interest in {subj}",
            f"A list of unrelated grievances about how {aud} handled previous projects",
        ]
        expl = (
            f"Rhetorically effective evidence matches the values and decision criteria of the target audience. "
            f"Cost-conscious {aud} are most persuaded by verifiable multi-year fiscal comparisons directly tied to {exigence}."
        )
        qs.append(q(f"lang-u2-aud-evid-{i:02d}", 2, "audience-evidence", 1350 + (i % 5) * 50, prompt, ans, dists, expl))

        # 2B. Evaluating Commentary / Relevance (12)
        prompt2 = (
            f"In a paragraph arguing that {policy} curbs {exigence}, a student includes data from {allies} showing a 28% drop in incidents. "
            f"Which sentence of commentary best connects this evidence to the paragraph's claim?"
        )
        ans2 = f"This 28% reduction demonstrates that {policy} addresses the root mechanics of {exigence}, not merely its symptoms."
        dists2 = [
            f"This statistic proves that {allies} have been publishing reports for many years.",
            "Therefore, 28% is an interesting number that readers should remember.",
            f"In conclusion, {subj} is a widely debated issue with many sides.",
        ]
        expl2 = (
            f"Strong commentary explains how the evidence proves the claim rather than restating the number or drifting into generality. "
            f"Linking the 28% drop to the root mechanics of {exigence} completes the logical bridge."
        )
        qs.append(q(f"lang-u2-commentary-{i:02d}", 2, "evidence-commentary", 1400 + (i % 4) * 50, prompt2, ans2, dists2, expl2))

    # 2C. Audience Assumptions & Implicit Values (9)
    for i, (subj, aud, exigence, policy, rival, allies) in enumerate(DOMAINS[:9], 1):
        prompt3 = (
            f"Read the excerpt below:\n\n"
            f"> \"No member of {aud} wants to be remembered for leaving the next generation with avoidable {exigence}. "
            f"Investing in {policy} today is simply fiscal stewardship.\"\n\n"
            f"What assumption about {aud} underlies the speaker's appeal?"
        )
        ans3 = "They value both long-term public legacy and responsible financial stewardship"
        dists3 = [
            f"They are unfamiliar with the basic definition of {subj}",
            "They prefer symbolic gestures over measurable outcomes",
            f"They believe {rival} has already solved {exigence}",
        ]
        expl3 = (
            f"Speakers frame arguments around values they assume the audience already holds. "
            f"Invoking legacy ('remembered for') and 'fiscal stewardship' assumes {aud} care about reputation and prudent spending."
        )
        qs.append(q(f"lang-u2-assumption-{i:02d}", 2, "audience-values", 1450 + (i % 4) * 50, prompt3, ans3, dists3, expl3))
    return qs


# ---------------------------------------------------------------------------
# Unit 3: Claims, Evidence, and Line of Reasoning (33 questions)
# ---------------------------------------------------------------------------
def build_unit3() -> list[dict]:
    qs: list[dict] = []
    for i, (subj, aud, exigence, policy, rival, allies) in enumerate(DOMAINS, 1):
        # 3A. Adding/Deleting Sentences for Focus (12)
        prompt = (
            f"A paragraph argues that {policy} reduces {exigence} more effectively than {rival}. "
            f"The writer is considering adding this sentence: \"In 1974, a museum in another country hosted an exhibition loosely inspired by {subj}.\" "
            f"Should the writer add this sentence?"
        )
        ans = "No, because it introduces a historical tangent that interrupts the paragraph's line of reasoning"
        dists = [
            f"Yes, because any mention of {subj} strengthens the argument's credibility",
            "Yes, because adding a date automatically provides quantitative evidence",
            f"No, because the sentence contradicts the writer's support for {policy}",
        ]
        expl = (
            f"Every sentence in a body paragraph must advance the paragraph's controlling claim. "
            f"An unrelated 1974 museum anecdote distracts from the comparison between {policy} and {rival}."
        )
        qs.append(q(f"lang-u3-focus-{i:02d}", 3, "line-of-reasoning", 1350 + (i % 4) * 50, prompt, ans, dists, expl))

        # 3B. Identifying Logical Gap / Unstated Warrant (12)
        prompt2 = (
            f"Read the argument below:\n\n"
            f"> \"Pilot districts that adopted {policy} saw lower rates of {exigence} within two years. "
            f"Therefore, every district nationwide should replace {rival} with {policy} immediately.\"\n\n"
            f"Which unstated assumption weakens the leap from evidence to conclusion?"
        )
        ans2 = "That local conditions in the pilot districts generalize identically to all districts nationwide"
        dists2 = [
            f"That {exigence} is a measurable phenomenon",
            "That pilot districts kept records for at least two years",
            f"That {policy} and {rival} are distinct approaches",
        ]
        expl2 = (
            "Generalizing from pilot programs to a universal mandate requires assuming comparable local constraints. "
            "Ignoring regional cost, climate, or infrastructure differences creates a hasty-generalization gap."
        )
        qs.append(q(f"lang-u3-warrant-{i:02d}", 3, "logical-reasoning", 1500 + (i % 4) * 50, prompt2, ans2, dists2, expl2))

    # 3C. Ordering / Progression of Claims (9)
    for i, (subj, aud, exigence, policy, rival, allies) in enumerate(DOMAINS[:9], 1):
        prompt3 = (
            f"A writer structures an essay on {subj} in three steps: (1) documents rising {exigence}, "
            f"(2) explains why {rival} fails to address its cause, and (3) proposes {policy} with funding benchmarks. "
            f"Which best describes this line of reasoning?"
        )
        ans3 = "Problem-cause-solution progression that builds urgency before evaluating remedies"
        dists3 = [
            f"Chronological narrative tracing the biography of {allies}",
            f"Circular reasoning that assumes {policy} works without evidence",
            "Purely descriptive classification with no evaluative claim",
        ]
        expl3 = (
            "Establishing the problem, diagnosing why the current remedy fails, and proposing a targeted fix is a classic problem-cause-solution line of reasoning. "
            "Each step prepares the reader to accept the next claim."
        )
        qs.append(q(f"lang-u3-progression-{i:02d}", 3, "line-of-reasoning", 1400 + (i % 4) * 50, prompt3, ans3, dists3, expl3))
    return qs


# ---------------------------------------------------------------------------
# Unit 4: Methods of Development & Organization (33 questions)
# ---------------------------------------------------------------------------
def build_unit4() -> list[dict]:
    qs: list[dict] = []
    for i, (subj, aud, exigence, policy, rival, allies) in enumerate(DOMAINS, 1):
        # 4A. Identifying Method of Development (12)
        prompt = (
            f"Read the excerpt below:\n\n"
            f"> \"Whereas {rival} treats {exigence} as an isolated emergency to be patched after damage occurs, "
            f"{policy} redesigns the underlying system so shocks are absorbed before they cascade.\"\n\n"
            f"Which method of development does the writer primarily use in this sentence?"
        )
        ans = "Comparison and contrast to highlight a structural difference between two approaches"
        dists = [
            "Extended narrative anecdote drawn from personal memory",
            "Process analysis listing step-by-step installation instructions",
            "Etymological definition tracing the historical origin of a term",
        ]
        expl = (
            f"The subordinating conjunction 'Whereas' explicitly sets up a comparison-and-contrast structure. "
            f"It juxtaposes reactive patching ({rival}) against systemic prevention ({policy})."
        )
        qs.append(q(f"lang-u4-method-{i:02d}", 4, "methods-of-development", 1350 + (i % 4) * 50, prompt, ans, dists, expl))

        # 4B. Strategic Transitions (12)
        prompt2 = (
            f"Read the two sentences below:\n\n"
            f"> \"[1] Initial capital costs for {policy} exceed those of {rival} by nearly 15 percent. "
            f"[2] [TRANSITION], over a fifteen-year operating window, {policy} saves taxpayers three times that difference by curbing {exigence}.\"\n\n"
            f"Which transition best clarifies the logical relationship between sentences 1 and 2?"
        )
        ans2 = "Nevertheless"
        dists2 = ["Similarly", "Consequently", "For instance"]
        expl2 = (
            "Sentence 1 concedes a higher upfront cost, while sentence 2 pivots to a stronger long-term savings advantage. "
            "'Nevertheless' accurately signals this concessive contrast, whereas 'Similarly', 'Consequently', and 'For instance' misstate the relationship."
        )
        qs.append(q(f"lang-u4-transition-{i:02d}", 4, "transitions", 1350 + (i % 5) * 50, prompt2, ans2, dists2, expl2))

    # 4C. Function of Opening Anecdote / Introduction (9)
    for i, (subj, aud, exigence, policy, rival, allies) in enumerate(DOMAINS[:9], 1):
        prompt3 = (
            f"An essay arguing for {policy} opens with a vivid three-sentence portrait of a single neighborhood enduring {exigence}, "
            f"then shifts in paragraph 2 to statewide data compiled by {allies}. "
            f"What is the rhetorical function of moving from the anecdote to the statewide data?"
        )
        ans3 = f"To humanize the stakes of {exigence} before proving that the problem is systemic rather than isolated"
        dists3 = [
            "To contradict the emotional tone of the opening with unrelated statistics",
            f"To show that {allies} disagree with the neighborhood's experience",
            f"To delay stating the topic of {subj} until the conclusion",
        ]
        expl3 = (
            "Pairing a concrete micro-level anecdote with macro-level data combines pathos with logos. "
            "The anecdote engages the reader emotionally, while the data proves the case represents a broader systemic trend."
        )
        qs.append(q(f"lang-u4-intro-func-{i:02d}", 4, "organization", 1450 + (i % 4) * 50, prompt3, ans3, dists3, expl3))
    return qs


# ---------------------------------------------------------------------------
# Unit 5: Line of Reasoning & Word Choice (33 questions)
# ---------------------------------------------------------------------------
def build_unit5() -> list[dict]:
    qs: list[dict] = []
    for i, (subj, aud, exigence, policy, rival, allies) in enumerate(DOMAINS, 1):
        # 5A. Connotation & Diction Analysis (12)
        prompt = (
            f"Read the sentence below:\n\n"
            f"> \"By clinging to {rival}, {aud} have turned a manageable challenge in {subj} into a slow-motion hemorrhage of public funds.\"\n\n"
            f"What is the primary rhetorical effect of the words \"clinging\" and \"hemorrhage\"?"
        )
        ans = f"They portray {rival} as stubbornly irrational and frame financial loss as an urgent, life-threatening drain"
        dists = [
            f"They establish a neutral, detached scientific tone toward {aud}",
            f"They suggest that {exigence} is a minor clerical error easily reversed",
            f"They praise {aud} for showing loyalty to traditional infrastructure",
        ]
        expl = (
            "Charged diction shapes the reader's judgment without needing an explicit label. "
            "'Clinging' implies stubborn attachment, while the medical metaphor 'hemorrhage' conveys severe, ongoing loss."
        )
        qs.append(q(f"lang-u5-diction-{i:02d}", 5, "word-choice", 1400 + (i % 4) * 50, prompt, ans, dists, expl))

        # 5B. Revising for Precision & Concision (12)
        prompt2 = (
            f"A student writes: \"Due to the fact that there is a big problem with {exigence}, it is very important that {aud} really start thinking about {policy}.\" "
            f"Which revision best improves precision and academic concision without losing meaning?"
        )
        ans2 = f"Because {exigence} is escalating, {aud} should prioritize {policy}."
        dists2 = [
            f"Because of the fact that {exigence} is a very big problem, {aud} must truly begin to consider {policy}.",
            f"{exigence.capitalize()} happens, and {aud} have thoughts about {policy}.",
            f"In light of all things related to {subj}, {policy} is something that exists for {aud}.",
        ]
        expl2 = (
            "Effective revision strips wordy filler ('Due to the fact that', 'really start thinking about') and replaces vague modifiers ('big') with precise verbs. "
            "The correct choice states the causal link directly in nine crisp words."
        )
        qs.append(q(f"lang-u5-concision-{i:02d}", 5, "precision-concision", 1350 + (i % 4) * 50, prompt2, ans2, dists2, expl2))

    # 5C. Cohesion & Pronoun Reference (10)
    for i, (subj, aud, exigence, policy, rival, allies) in enumerate(DOMAINS[:10], 1):
        prompt3 = (
            f"Read the draft sentences below:\n\n"
            f"> \"Representatives from {allies} met with {aud} to compare {policy} against {rival}. They argued that it would fail within five years.\"\n\n"
            f"Which revision best fixes the ambiguity in the second sentence?"
        )
        ans3 = f"Representatives from {allies} argued that {rival} would fail within five years."
        dists3 = [
            "They argued that the plan would definitely fail within five years.",
            "It was argued by them that this would fail within five years.",
            f"Representatives from {allies} met with {aud} and argued that it would fail.",
        ]
        expl3 = (
            f"Broad pronouns ('They', 'it') blur cohesion when two plural groups and two policies appear in the preceding sentence. "
            f"Naming both the speaker ({allies}) and the specific policy ({rival}) eliminates the ambiguity."
        )
        qs.append(q(f"lang-u5-cohesion-{i:02d}", 5, "cohesion", 1400 + (i % 4) * 50, prompt3, ans3, dists3, expl3))
    return qs


# ---------------------------------------------------------------------------
# Unit 6: Claims, Evidence, and Rhetorical Style (33 questions)
# ---------------------------------------------------------------------------
def build_unit6() -> list[dict]:
    qs: list[dict] = []
    for i, (subj, aud, exigence, policy, rival, allies) in enumerate(DOMAINS, 1):
        # 6A. Parallelism & Syntax for Emphasis (12)
        prompt = (
            f"A writer wants to revise the following sentence for parallel structure and rhetorical punch:\n\n"
            f"> \"{policy.capitalize()} lowers {exigence}, is saving taxpayer money, and the public will trust {aud} more.\"\n\n"
            f"Which revision best achieves parallel structure?"
        )
        ans = f"{policy.capitalize()} lowers {exigence}, saves taxpayer money, and strengthens public trust in {aud}."
        dists = [
            f"{policy.capitalize()} is lowering {exigence}, saves taxpayer money, and public trust in {aud} increases.",
            f"{policy.capitalize()} lowers {exigence}, saving taxpayer money, and to strengthen public trust in {aud}.",
            f"Lowering {exigence}, {policy} saves taxpayer money and public trust is strengthened.",
        ]
        expl = (
            f"Parallel structure matches grammatical forms across a series—here three active present-tense verbs ('lowers', 'saves', 'strengthens'). "
            f"Parallelism sharpens rhythm and clarifies that all three outcomes stem from {policy}."
        )
        qs.append(q(f"lang-u6-parallel-{i:02d}", 6, "syntax-parallelism", 1350 + (i % 4) * 50, prompt, ans, dists, expl))

        # 6B. Evaluating Source Credibility & Bias (12)
        prompt2 = (
            f"While researching {subj}, a student finds two sources: (A) a peer-reviewed longitudinal study by {allies} "
            f"documenting {exigence}, and (B) a promotional brochure funded by a trade group that profits from {rival}. "
            f"How should the student handle Source B in a synthesis essay?"
        )
        ans2 = f"Cite Source B only to represent the industry's stated rationale while noting its financial stake in {rival}"
        dists2 = [
            "Treat Source B as equally objective to Source A to appear balanced",
            f"Use Source B as the primary statistical proof for {exigence}",
            "Quote Source B without attribution so readers focus only on its claims",
        ]
        expl2 = (
            "Source evaluation weighs methodology and potential conflict of interest. "
            "A biased brochure cannot serve as neutral proof, but it can legitimately illustrate the opposing stakeholder's position when contextualized."
        )
        qs.append(q(f"lang-u6-source-eval-{i:02d}", 6, "source-credibility", 1450 + (i % 4) * 50, prompt2, ans2, dists2, expl2))

    # 6C. Sentence Combining for Subordination (9)
    for i, (subj, aud, exigence, policy, rival, allies) in enumerate(DOMAINS[:9], 1):
        prompt3 = (
            f"Combine the two sentences below so that the long-term benefit of {policy} receives the main syntactic emphasis:\n\n"
            f"> \"{policy.capitalize()} requires new training for staff. {policy.capitalize()} cuts {exigence} in half within five years.\""
        )
        ans3 = f"Although {policy} requires new training for staff, it cuts {exigence} in half within five years."
        dists3 = [
            f"Although {policy} cuts {exigence} in half within five years, it requires new training for staff.",
            f"{policy.capitalize()} requires new training for staff, and it cuts {exigence} in half within five years.",
            f"{policy.capitalize()} requires new training for staff; moreover, it cuts {exigence} in half within five years.",
        ]
        expl3 = (
            "Subordination places the less important idea in a dependent clause ('Although...') and the emphasized idea in the independent main clause. "
            "Putting the 50% reduction in the main clause highlights the long-term benefit."
        )
        qs.append(q(f"lang-u6-subord-{i:02d}", 6, "syntax-subordination", 1450 + (i % 4) * 50, prompt3, ans3, dists3, expl3))
    return qs


# ---------------------------------------------------------------------------
# Unit 7: Complexity, Qualification, and Modifiers (33 questions)
# ---------------------------------------------------------------------------
def build_unit7() -> list[dict]:
    qs: list[dict] = []
    for i, (subj, aud, exigence, policy, rival, allies) in enumerate(DOMAINS, 1):
        # 7A. Qualifying Absolute Claims (12)
        prompt = (
            f"A student writes: \"{policy.capitalize()} will completely eliminate {exigence} in every community overnight.\" "
            f"Why should the student qualify this claim for an AP English Language argument?"
        )
        ans = "Overstated absolutes ('completely', 'every', 'overnight') are easily refuted by a single counterexample and erode ethos"
        dists = [
            "Qualified claims are always shorter than absolute claims",
            f"AP arguments should avoid taking any position on {subj}",
            "Adding absolutes is only allowed in the conclusion paragraph",
        ]
        expl = (
            f"Qualification strengthens an argument by defining realistic scope and conditions. "
            f"Absolute language invites easy refutation and signals to {aud} that the writer has ignored practical limits."
        )
        qs.append(q(f"lang-u7-qualify-{i:02d}", 7, "qualification", 1400 + (i % 4) * 50, prompt, ans, dists, expl))

        # 7B. Punctuation / Nonrestrictive Modifiers & Appositives (12)
        prompt2 = (
            f"Read the sentence below:\n\n"
            f"> \"{policy.capitalize()}—an approach long championed by {allies}—addresses {exigence} more durably than {rival}.\"\n\n"
            f"What is the rhetorical function of the em-dash appositive phrase?"
        )
        ans2 = f"It inserts authoritative backing from {allies} mid-sentence to reinforce credibility without breaking momentum"
        dists2 = [
            f"It signals that the writer doubts the expertise of {allies}",
            f"It introduces an unrelated counterargument favoring {rival}",
            f"It restricts the claim only to policies invented by {allies}",
        ]
        expl2 = (
            f"Em dashes set off nonrestrictive modifiers with greater emphasis than parentheses. "
            f"Here the appositive smoothly bolsters ethos by crediting {allies} right before the main verb."
        )
        qs.append(q(f"lang-u7-modifier-{i:02d}", 7, "modifiers-punctuation", 1450 + (i % 4) * 50, prompt2, ans2, dists2, expl2))

    # 7C. Recognizing Complexity / Tension in a Passage (9)
    for i, (subj, aud, exigence, policy, rival, allies) in enumerate(DOMAINS[:9], 1):
        prompt3 = (
            f"Read the excerpt below:\n\n"
            f"> \"{policy.capitalize()} is no panacea: without transparent oversight from {aud}, even well-funded programs can stall. "
            f"Yet perfecting oversight should not become an excuse to prolong {rival} while {exigence} intensifies.\"\n\n"
            f"Which statement best describes the speaker's stance?"
        )
        ans3 = f"Pragmatic support for {policy} paired with an insistence on accountability and timely action"
        dists3 = [
            f"Complete rejection of both {policy} and {rival} as unworkable",
            f"Uncritical enthusiasm claiming {policy} requires no oversight",
            f"Indifference to whether {exigence} worsens in the near term",
        ]
        expl3 = (
            f"Complex arguments hold two truths in tension: acknowledging implementation risks ('no panacea') while rejecting paralysis. "
            f"The speaker supports {policy} pragmatically, insisting on oversight without delay."
        )
        qs.append(q(f"lang-u7-complexity-{i:02d}", 7, "complexity-nuance", 1500 + (i % 4) * 50, prompt3, ans3, dists3, expl3))
    return qs


# ---------------------------------------------------------------------------
# Unit 8: Stylistic Choices, Tone, and Comparisons (33 questions)
# ---------------------------------------------------------------------------
def build_unit8() -> list[dict]:
    qs: list[dict] = []
    for i, (subj, aud, exigence, policy, rival, allies) in enumerate(DOMAINS, 1):
        # 8A. Analyzing Analogies & Metaphors (12)
        prompt = (
            f"Read the excerpt below:\n\n"
            f"> \"Relying on {rival} to stop {exigence} is like bailing out a leaking boat with a teacup while refusing to patch the hull.\"\n\n"
            f"What is the primary rhetorical purpose of this analogy?"
        )
        ans = f"To illustrate that {rival} expends effort on symptoms while leaving the structural cause of {exigence} intact"
        dists = [
            f"To prove mathematically that {policy} costs less than a boat repair",
            f"To argue that {aud} lack any financial resources to address {subj}",
            f"To lighten the tone so readers stop worrying about {exigence}",
        ]
        expl = (
            "Analogies map an unfamiliar or abstract policy failure onto an immediately recognizable physical scenario. "
            "Bailing with a teacup while ignoring the hull dramatizes the futility of treating symptoms instead of root causes."
        )
        qs.append(q(f"lang-u8-analogy-{i:02d}", 8, "comparisons-analogies", 1400 + (i % 4) * 50, prompt, ans, dists, expl))

        # 8B. Identifying Tone Shifts (12)
        prompt2 = (
            f"Read the excerpt below:\n\n"
            f"> \"In theory, {rival} promises effortless stability. In practice, however, every storm exposes its brittle margins, "
            f"leaving {aud} to explain why preventable {exigence} keeps recurring.\"\n\n"
            f"Which pair of words best characterizes the tone shift from the first sentence to the second?"
        )
        ans2 = "From measured and ironic to pointed and critical"
        dists2 = [
            "From nostalgic and sentimental to celebratory",
            "From apathetic and bored to bewildered",
            "From overly technical to whimsical",
        ]
        expl2 = (
            "The contrast between 'In theory... promises' and 'In practice... brittle margins' creates an ironic pivot into pointed critique. "
            "Tracking signal words like 'however' and 'brittle' reveals the shift in attitude."
        )
        qs.append(q(f"lang-u8-tone-{i:02d}", 8, "tone-shifts", 1450 + (i % 5) * 50, prompt2, ans2, dists2, expl2))

    # 8C. Irony & Understatement (9)
    for i, (subj, aud, exigence, policy, rival, allies) in enumerate(DOMAINS[:9], 1):
        prompt3 = (
            f"Read the sentence below:\n\n"
            f"> \"Calling {rival} a 'long-term solution' to {exigence} is generous, given that it has failed three audits in four years.\"\n\n"
            f"How does the speaker use understatement ('is generous') in this sentence?"
        )
        ans3 = f"To sharpen the critique of {rival} by contrasting polite phrasing with a damning factual record"
        dists3 = [
            f"To concede that {rival} has succeeded in most recent audits",
            f"To show genuine gratitude toward the defenders of {rival}",
            "To suggest that four years is too short to evaluate any policy",
        ]
        expl3 = (
            "Understatement achieves ironic bite when restrained language ('is generous') is juxtaposed with stark contrary evidence ('failed three audits in four years'). "
            "The restraint makes the speaker sound disciplined rather than hyperbolic."
        )
        qs.append(q(f"lang-u8-irony-{i:02d}", 8, "irony-understatement", 1500 + (i % 4) * 50, prompt3, ans3, dists3, expl3))
    return qs


# ---------------------------------------------------------------------------
# Unit 9: Counterarguments, Rebuttals, and Synthesis (34 questions)
# ---------------------------------------------------------------------------
def build_unit9() -> list[dict]:
    qs: list[dict] = []
    for i, (subj, aud, exigence, policy, rival, allies) in enumerate(DOMAINS, 1):
        # 9A. Strategic Concession + Rebuttal (12)
        prompt = (
            f"Read the excerpt below:\n\n"
            f"> \"Critics rightly note that transitioning to {policy} demands upfront staff retraining. "
            f"Yet focusing solely on transition costs ignores the compounding annual expenses of {exigence} under {rival}.\"\n\n"
            f"Why does the speaker begin by conceding the critics' point?"
        )
        ans = "To build credibility by acknowledging a legitimate constraint before reframing the issue around total long-term cost"
        dists = [
            f"To abandon the thesis in favor of {rival}",
            "To imply that staff retraining is impossible to fund",
            f"To distract {aud} from the existence of {exigence}",
        ]
        expl = (
            "A well-placed concession shows fair-mindedness and disarms objections before the rebuttal pivots to a broader criterion. "
            "Here the speaker grants retraining costs, then reframes the debate around compounding expenses."
        )
        qs.append(q(f"lang-u9-concession-{i:02d}", 9, "counterargument-rebuttal", 1400 + (i % 4) * 50, prompt, ans, dists, expl))

        # 9B. Synthesis: Placing Sources in Conversation (12)
        prompt2 = (
            f"In a synthesis essay on {subj}, Source A ({allies}) provides empirical data showing {policy} cuts {exigence}, "
            f"while Source C (a fiscal analyst for {aud}) warns that rapid rollouts strain annual budgets. "
            f"Which sentence best synthesizes Sources A and C in service of a nuanced argument?"
        )
        ans2 = f"While Source C's budget warning justifies a phased rollout, Source A's data confirm that delaying {policy} altogether is costlier."
        dists2 = [
            f"Source A talks about {policy}, and Source C talks about budgets.",
            "Because Source C mentions costs, Source A's empirical data must be inaccurate.",
            f"Both Source A and Source C agree that {rival} should be expanded immediately.",
        ]
        expl2 = (
            "True synthesis places sources in active dialogue rather than summarizing them separately. "
            "Using Source C to shape the implementation ('phased rollout') while upholding Source A's core finding integrates both perspectives."
        )
        qs.append(q(f"lang-u9-synthesis-{i:02d}", 9, "synthesis", 1500 + (i % 4) * 50, prompt2, ans2, dists2, expl2))

    # 9C. Avoiding Straw-Man Counterarguments (10)
    for i, (subj, aud, exigence, policy, rival, allies) in enumerate(DOMAINS[:10], 1):
        prompt3 = (
            f"A student drafting a counterargument paragraph on {subj} writes: "
            f"\"Opponents of {policy} simply do not care about {exigence} and refuse to read basic science.\" "
            f"Which revision replaces this straw-man fallacy with a credible counterargument?"
        )
        ans3 = f"Skeptics of {policy} contend that limited local budgets are better spent on {rival} until {policy}'s long-term maintenance costs are proven."
        dists3 = [
            f"Opponents of {policy} are obviously biased and have never studied {subj}.",
            f"Some people disagree with {policy}, which is completely wrong.",
            f"Nobody with common sense would ever prefer {rival} over {policy}.",
        ]
        expl3 = (
            "A credible counterargument represents the strongest, most reasonable version of the opposing view before refuting it. "
            "Framing skepticism around budget constraints and maintenance proof avoids attacking a caricature."
        )
        qs.append(q(f"lang-u9-strawman-{i:02d}", 9, "counterargument-rebuttal", 1450 + (i % 5) * 50, prompt3, ans3, dists3, expl3))
    return qs


def main() -> None:
    questions = (
        build_unit1()
        + build_unit2()
        + build_unit3()
        + build_unit4()
        + build_unit5()
        + build_unit6()
        + build_unit7()
        + build_unit8()
        + build_unit9()
    )
    validate_batch(questions, expected_count=300, expected_units=9, min_hard=270)
    write_seed_sql(
        OUT_SQL,
        "Seed 300 original, CED-aligned AP English Language & Composition questions across all 9 units.",
        questions,
    )
    # Prepend course registration SQL so FK constraint is satisfied cleanly
    existing = OUT_SQL.read_text(encoding="utf-8")
    OUT_SQL.write_text(COURSE_INSERT_SQL + existing, encoding="utf-8")
    print("Prepended ap-english-lang course upsert to migration.")


if __name__ == "__main__":
    main()
