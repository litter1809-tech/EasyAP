-- EasyAP schema and Wave 1 seed for Supabase project ssdrkxoywkdprioregip.
-- Run in the Supabase SQL editor as the postgres role, then set .streamlit/secrets.toml.

-- ---------------------------------------------------------------------------
-- 1. Tables
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS public.courses (
    slug TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    exam_date TEXT NOT NULL DEFAULT 'May 2027',
    has_desmos BOOLEAN NOT NULL DEFAULT FALSE,
    has_formula_sheet BOOLEAN NOT NULL DEFAULT FALSE,
    unit_titles JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc', now())
);

CREATE TABLE IF NOT EXISTS public.questions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    seed_key TEXT NOT NULL UNIQUE,
    course_slug TEXT NOT NULL REFERENCES public.courses(slug) ON DELETE CASCADE,
    unit_number INTEGER NOT NULL CHECK (unit_number BETWEEN 1 AND 12),
    topic_tag TEXT NOT NULL,
    elo_rating INTEGER NOT NULL DEFAULT 1200 CHECK (elo_rating BETWEEN 800 AND 1900),
    question_type TEXT NOT NULL CHECK (question_type IN ('mcq', 'stimulus_mcq', 'frq_checkpoint')),
    prompt_md TEXT NOT NULL,
    choices_json JSONB,
    correct_answer TEXT,
    accepted_answers_json JSONB,
    explanation_steps_md TEXT NOT NULL,
    sympy_verified BOOLEAN NOT NULL DEFAULT FALSE,
    status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'flagged', 'retired')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc', now()),
    CHECK (
        (question_type IN ('mcq', 'stimulus_mcq') AND choices_json IS NOT NULL AND correct_answer IS NOT NULL)
        OR
        (question_type = 'frq_checkpoint' AND accepted_answers_json IS NOT NULL)
    )
);

CREATE TABLE IF NOT EXISTS public.micro_lessons (
    course_slug TEXT NOT NULL REFERENCES public.courses(slug) ON DELETE CASCADE,
    topic_tag TEXT NOT NULL,
    title TEXT NOT NULL,
    rule_summary_md TEXT NOT NULL,
    worked_example_md TEXT NOT NULL,
    common_trap_md TEXT NOT NULL,
    PRIMARY KEY (course_slug, topic_tag)
);

CREATE TABLE IF NOT EXISTS public.profiles (
    user_id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    selected_course_slug TEXT REFERENCES public.courses(slug) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc', now()),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc', now())
);

CREATE TABLE IF NOT EXISTS public.user_progress (
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    course_slug TEXT NOT NULL REFERENCES public.courses(slug) ON DELETE CASCADE,
    rating DOUBLE PRECISION NOT NULL DEFAULT 1200.0,
    rd DOUBLE PRECISION NOT NULL DEFAULT 250.0 CHECK (rd >= 0),
    attempts_count INTEGER NOT NULL DEFAULT 0 CHECK (attempts_count >= 0),
    correct_count INTEGER NOT NULL DEFAULT 0 CHECK (correct_count >= 0),
    current_streak INTEGER NOT NULL DEFAULT 0 CHECK (current_streak >= 0),
    best_streak INTEGER NOT NULL DEFAULT 0 CHECK (best_streak >= 0),
    last_attempt_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc', now()),
    PRIMARY KEY (user_id, course_slug)
);

CREATE TABLE IF NOT EXISTS public.attempts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    course_slug TEXT NOT NULL REFERENCES public.courses(slug) ON DELETE CASCADE,
    question_id UUID NOT NULL REFERENCES public.questions(id) ON DELETE CASCADE,
    selected_answer TEXT NOT NULL DEFAULT '',
    is_correct BOOLEAN NOT NULL,
    elapsed_seconds INTEGER NOT NULL CHECK (elapsed_seconds BETWEEN 0 AND 3600),
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc', now())
);

CREATE TABLE IF NOT EXISTS public.suggestions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES auth.users(id) ON DELETE SET NULL,
    category TEXT NOT NULL,
    message TEXT NOT NULL CHECK (char_length(message) BETWEEN 1 AND 600),
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc', now())
);

-- ---------------------------------------------------------------------------
-- 2. Indexes
-- ---------------------------------------------------------------------------

CREATE INDEX IF NOT EXISTS idx_questions_course_unit_elo
    ON public.questions (course_slug, unit_number, elo_rating);

CREATE INDEX IF NOT EXISTS idx_attempts_user_course_created
    ON public.attempts (user_id, course_slug, created_at DESC);

CREATE INDEX IF NOT EXISTS idx_attempts_user_question
    ON public.attempts (user_id, question_id);

CREATE INDEX IF NOT EXISTS idx_user_progress_user_course
    ON public.user_progress (user_id, course_slug);

-- ---------------------------------------------------------------------------
-- 3. Timestamp triggers
-- ---------------------------------------------------------------------------

CREATE OR REPLACE FUNCTION public.set_updated_at()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.updated_at := timezone('utc', now());
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS profiles_set_updated_at ON public.profiles;
CREATE TRIGGER profiles_set_updated_at
    BEFORE UPDATE ON public.profiles
    FOR EACH ROW
    EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS user_progress_set_updated_at ON public.user_progress;
CREATE TRIGGER user_progress_set_updated_at
    BEFORE UPDATE ON public.user_progress
    FOR EACH ROW
    EXECUTE FUNCTION public.set_updated_at();

-- ---------------------------------------------------------------------------
-- 4. Signup profile trigger
-- ---------------------------------------------------------------------------

CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = public
AS $$
BEGIN
    INSERT INTO public.profiles (user_id)
    VALUES (NEW.id)
    ON CONFLICT (user_id) DO NOTHING;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
CREATE TRIGGER on_auth_user_created
    AFTER INSERT ON auth.users
    FOR EACH ROW
    EXECUTE FUNCTION public.handle_new_user();

-- ---------------------------------------------------------------------------
-- 5. Row-Level Security
-- ---------------------------------------------------------------------------

ALTER TABLE public.courses ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.questions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.micro_lessons ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_progress ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.attempts ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.suggestions ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS courses_select_authenticated ON public.courses;
CREATE POLICY courses_select_authenticated
    ON public.courses FOR SELECT TO authenticated
    USING (TRUE);

DROP POLICY IF EXISTS questions_select_authenticated ON public.questions;
CREATE POLICY questions_select_authenticated
    ON public.questions FOR SELECT TO authenticated
    USING (status = 'active');

DROP POLICY IF EXISTS micro_lessons_select_authenticated ON public.micro_lessons;
CREATE POLICY micro_lessons_select_authenticated
    ON public.micro_lessons FOR SELECT TO authenticated
    USING (TRUE);

DROP POLICY IF EXISTS profiles_select_own ON public.profiles;
CREATE POLICY profiles_select_own
    ON public.profiles FOR SELECT TO authenticated
    USING (auth.uid() = user_id);

DROP POLICY IF EXISTS profiles_insert_own ON public.profiles;
CREATE POLICY profiles_insert_own
    ON public.profiles FOR INSERT TO authenticated
    WITH CHECK (auth.uid() = user_id);

DROP POLICY IF EXISTS profiles_update_own ON public.profiles;
CREATE POLICY profiles_update_own
    ON public.profiles FOR UPDATE TO authenticated
    USING (auth.uid() = user_id)
    WITH CHECK (auth.uid() = user_id);

DROP POLICY IF EXISTS user_progress_select_own ON public.user_progress;
CREATE POLICY user_progress_select_own
    ON public.user_progress FOR SELECT TO authenticated
    USING (auth.uid() = user_id);

DROP POLICY IF EXISTS user_progress_insert_own ON public.user_progress;
CREATE POLICY user_progress_insert_own
    ON public.user_progress FOR INSERT TO authenticated
    WITH CHECK (auth.uid() = user_id);

DROP POLICY IF EXISTS user_progress_update_own ON public.user_progress;
CREATE POLICY user_progress_update_own
    ON public.user_progress FOR UPDATE TO authenticated
    USING (auth.uid() = user_id)
    WITH CHECK (auth.uid() = user_id);

DROP POLICY IF EXISTS attempts_select_own ON public.attempts;
CREATE POLICY attempts_select_own
    ON public.attempts FOR SELECT TO authenticated
    USING (auth.uid() = user_id);

DROP POLICY IF EXISTS attempts_insert_own ON public.attempts;
CREATE POLICY attempts_insert_own
    ON public.attempts FOR INSERT TO authenticated
    WITH CHECK (auth.uid() = user_id);

DROP POLICY IF EXISTS suggestions_insert_authenticated ON public.suggestions;
CREATE POLICY suggestions_insert_authenticated
    ON public.suggestions FOR INSERT TO authenticated
    WITH CHECK (user_id IS NULL OR auth.uid() = user_id);

REVOKE ALL ON public.suggestions FROM anon, authenticated;
GRANT INSERT ON public.suggestions TO authenticated;

GRANT USAGE ON SCHEMA public TO anon, authenticated;
GRANT SELECT ON public.courses, public.questions, public.micro_lessons TO authenticated;
GRANT SELECT, INSERT, UPDATE ON public.profiles, public.user_progress TO authenticated;
GRANT SELECT, INSERT ON public.attempts TO authenticated;

-- ---------------------------------------------------------------------------
-- 6. Wave 1 courses (ADR-003: 17 exam-based courses only)
-- ---------------------------------------------------------------------------

INSERT INTO public.courses
    (slug, title, category, exam_date, has_desmos, has_formula_sheet, unit_titles)
VALUES
    ('ap-calc-ab', 'AP Calculus AB', 'Math & Computer Science', 'May 2027', TRUE, FALSE,
     '{"1":"Limits and Continuity","2":"Differentiation: Definition and Fundamental Properties","3":"Differentiation: Composite, Implicit, and Inverse Functions","4":"Contextual Applications of Differentiation","5":"Analytical Applications of Differentiation","6":"Integration and Accumulation of Change","7":"Differential Equations","8":"Applications of Integration"}'::jsonb),
    ('ap-calc-bc', 'AP Calculus BC', 'Math & Computer Science', 'May 2027', TRUE, FALSE,
     '{"1":"Limits and Continuity","2":"Differentiation: Definition and Fundamental Properties","3":"Differentiation: Composite, Implicit, and Inverse Functions","4":"Contextual Applications of Differentiation","5":"Analytical Applications of Differentiation","6":"Integration and Accumulation of Change","7":"Differential Equations","8":"Applications of Integration","9":"Parametric Equations, Polar Coordinates, and Vector-Valued Functions","10":"Infinite Sequences and Series"}'::jsonb),
    ('ap-physics-c-mech', 'AP Physics C: Mechanics', 'Sciences', 'May 2027', FALSE, TRUE,
     '{"1":"Kinematics","2":"Newton''s Laws of Motion","3":"Work, Energy, and Power","4":"Systems of Particles and Linear Momentum","5":"Rotation","6":"Oscillations","7":"Gravitation"}'::jsonb),
    ('ap-physics-c-em', 'AP Physics C: E&M', 'Sciences', 'May 2027', FALSE, TRUE,
     '{"1":"Electrostatics","2":"Conductors, Capacitors, and Dielectrics","3":"Electric Circuits","4":"Magnetic Fields","5":"Electromagnetism"}'::jsonb),
    ('ap-physics-1', 'AP Physics 1', 'Sciences', 'May 2027', FALSE, TRUE,
     '{"1":"Kinematics","2":"Dynamics","3":"Circular Motion and Gravitation","4":"Energy","5":"Momentum","6":"Simple Harmonic Motion","7":"Torque and Rotational Motion"}'::jsonb),
    ('ap-precalculus', 'AP Precalculus', 'Math & Computer Science', 'May 2027', TRUE, FALSE,
     '{"1":"Polynomial and Rational Functions","2":"Exponential and Logarithmic Functions","3":"Trigonometric and Polar Functions","4":"Functions Involving Parameters, Vectors, and Matrices"}'::jsonb),
    ('ap-statistics', 'AP Statistics', 'Math & Computer Science', 'May 2027', TRUE, FALSE,
     '{"1":"Exploring One-Variable Data","2":"Exploring Two-Variable Data","3":"Collecting Data","4":"Probability, Random Variables, and Probability Distributions","5":"Sampling Distributions","6":"Inference for Categorical Data: Proportions","7":"Inference for Quantitative Data: Means","8":"Inference for Categorical Data: Chi-Square","9":"Inference for Quantitative Data: Slopes"}'::jsonb),
    ('ap-csa', 'AP Computer Science A', 'Math & Computer Science', 'May 2027', FALSE, FALSE,
     '{"1":"Primitive Types","2":"Using Objects","3":"Boolean Expressions and if Statements","4":"Iteration","5":"Writing Classes","6":"Array","7":"ArrayList","8":"2D Array","9":"Inheritance","10":"Recursion"}'::jsonb),
    ('ap-csp', 'AP Computer Science Principles', 'Math & Computer Science', 'May 2027', FALSE, FALSE,
     '{"1":"Creative Development","2":"Data","3":"Algorithms and Programming","4":"Computer Systems and Networks","5":"Impact of Computing"}'::jsonb),
    ('ap-chemistry', 'AP Chemistry', 'Sciences', 'May 2027', FALSE, TRUE,
     '{"1":"Atomic Structure and Properties","2":"Compound Structure and Properties","3":"Properties of Substances and Mixtures","4":"Chemical Reactions","5":"Kinetics","6":"Thermodynamics","7":"Equilibrium","8":"Acids and Bases","9":"Applications of Thermodynamics"}'::jsonb),
    ('ap-biology', 'AP Biology', 'Sciences', 'May 2027', FALSE, FALSE,
     '{"1":"Chemistry of Life","2":"Cell Structure and Function","3":"Cellular Energetics","4":"Cell Communication and Cell Cycle","5":"Heredity","6":"Gene Expression and Regulation","7":"Natural Selection","8":"Ecology"}'::jsonb),
    ('ap-us-history', 'AP US History', 'History & Social Sciences', 'May 2027', FALSE, FALSE,
     '{"1":"Period 1: 1491-1607","2":"Period 2: 1607-1754","3":"Period 3: 1754-1800","4":"Period 4: 1800-1848","5":"Period 5: 1844-1877","6":"Period 6: 1865-1898","7":"Period 7: 1890-1945","8":"Period 8: 1945-1980","9":"Period 9: 1980-Present"}'::jsonb),
    ('ap-world-history', 'AP World History: Modern', 'History & Social Sciences', 'May 2027', FALSE, FALSE,
     '{"1":"The Global Tapestry","2":"Networks of Exchange","3":"Land-Based Empires","4":"Transoceanic Interconnections","5":"Revolutions","6":"Consequences of Industrialization","7":"Global Conflict","8":"Cold War and Decolonization","9":"Globalization"}'::jsonb),
    ('ap-psychology', 'AP Psychology', 'History & Social Sciences', 'May 2027', FALSE, FALSE,
     '{"1":"Biological Bases of Behavior","2":"Cognition","3":"Development and Learning","4":"Social Psychology and Personality","5":"Mental and Physical Health"}'::jsonb),
    ('ap-macroeconomics', 'AP Macroeconomics', 'History & Social Sciences', 'May 2027', TRUE, FALSE,
     '{"1":"Basic Economic Concepts","2":"Economic Indicators and the Business Cycle","3":"National Income and Price Determination","4":"Financial Sector","5":"Long-Run Consequences of Stabilization Policies","6":"Open Economy: International Trade and Finance"}'::jsonb),
    ('ap-microeconomics', 'AP Microeconomics', 'History & Social Sciences', 'May 2027', TRUE, FALSE,
     '{"1":"Basic Economic Concepts","2":"Supply and Demand","3":"Production, Cost, and the Perfect Competition Model","4":"Imperfect Competition","5":"Factor Markets","6":"Market Failure and the Role of Government"}'::jsonb),
    ('ap-us-gov', 'AP US Government & Politics', 'History & Social Sciences', 'May 2027', FALSE, FALSE,
     '{"1":"Foundations of American Democracy","2":"Interactions Among Branches of Government","3":"Civil Liberties and Civil Rights","4":"American Political Ideologies and Beliefs","5":"Political Participation"}'::jsonb)
ON CONFLICT (slug) DO UPDATE SET
    title = EXCLUDED.title,
    category = EXCLUDED.category,
    exam_date = EXCLUDED.exam_date,
    has_desmos = EXCLUDED.has_desmos,
    has_formula_sheet = EXCLUDED.has_formula_sheet,
    unit_titles = EXCLUDED.unit_titles;

-- ---------------------------------------------------------------------------
-- 7. Wave 1 original CED-aligned question seed
-- ---------------------------------------------------------------------------

INSERT INTO public.questions
    (seed_key, course_slug, unit_number, topic_tag, elo_rating, question_type,
     prompt_md, choices_json, correct_answer, accepted_answers_json,
     explanation_steps_md, sympy_verified)
VALUES
    ('ab-u1-limit', 'ap-calc-ab', 1, 'evaluating-limits', 1100, 'mcq',
     'Evaluate lim_{x -> 3} (x^2 - 9) / (x - 3).',
     '[{"key":"A","text":"0"},{"key":"B","text":"3"},{"key":"C","text":"6"},{"key":"D","text":"The limit does not exist"}]'::jsonb,
     'C', NULL,
     'Factor the numerator as (x - 3)(x + 3). For x not equal to 3, cancel x - 3. Substitute x = 3 into x + 3 to get 6.', FALSE),
    ('ab-u3-derivative', 'ap-calc-ab', 3, 'power-rule', 1250, 'mcq',
     'If f(x) = x^3 - 4x, what is f''(2)?',
     '[{"key":"A","text":"4"},{"key":"B","text":"8"},{"key":"C","text":"12"},{"key":"D","text":"16"}]'::jsonb,
     'B', NULL,
     'Differentiate term by term: f''(x) = 3x^2 - 4. Substitute x = 2 to get 3(4) - 4 = 8.', FALSE),
    ('ab-u6-definite-integral', 'ap-calc-ab', 6, 'definite-integrals', 1350, 'frq_checkpoint',
     'Evaluate the definite integral of 3x^2 from x = 0 to x = 2. Enter the exact value.',
     NULL, NULL, '["8"]'::jsonb,
     'An antiderivative of 3x^2 is x^3. By the Fundamental Theorem of Calculus, evaluate 2^3 - 0^3 = 8.', TRUE),

    ('bc-u10-geometric-series', 'ap-calc-bc', 10, 'geometric-series', 1200, 'mcq',
     'The geometric series sum from n = 1 to infinity of (1/2)^n equals which value?',
     '[{"key":"A","text":"1/2"},{"key":"B","text":"1"},{"key":"C","text":"2"},{"key":"D","text":"It diverges"}]'::jsonb,
     'B', NULL,
     'The first term is 1/2 and the common ratio is 1/2. Use a / (1 - r) = (1/2) / (1/2) = 1.', FALSE),
    ('bc-u6-integration-parts', 'ap-calc-bc', 6, 'integration-by-parts', 1350, 'mcq',
     'What is the antiderivative of x e^x with respect to x?',
     '[{"key":"A","text":"e^x(x - 1) + C"},{"key":"B","text":"e^x(x + 1) + C"},{"key":"C","text":"x^2 e^x / 2 + C"},{"key":"D","text":"e^x + C"}]'::jsonb,
     'A', NULL,
     'Use integration by parts with u = x and dv = e^x dx. Then du = dx and v = e^x, so the integral is x e^x - e^x + C = e^x(x - 1) + C.', FALSE),
    ('bc-u3-log-derivative', 'ap-calc-bc', 3, 'chain-rule', 1400, 'frq_checkpoint',
     'If f(x) = ln(x^2 + 1), find f''(1). Enter the exact value.',
     NULL, NULL, '["1"]'::jsonb,
     'The derivative is f''(x) = 2x / (x^2 + 1). Substituting x = 1 gives 2 / 2 = 1.', TRUE),

    ('mech-u2-newton-second', 'ap-physics-c-mech', 2, 'newtons-second-law', 1100, 'mcq',
     'A 2 kg object has a net acceleration of 3 m/s^2. What is the net force on the object?',
     '[{"key":"A","text":"1.5 N"},{"key":"B","text":"5 N"},{"key":"C","text":"6 N"},{"key":"D","text":"18 N"}]'::jsonb,
     'C', NULL,
     'Use Newton second law: F_net = m a = (2 kg)(3 m/s^2) = 6 N.', FALSE),
    ('mech-u4-impulse', 'ap-physics-c-mech', 4, 'impulse-momentum', 1250, 'mcq',
     'A 1 kg ball moving at 4 m/s is brought to rest. What is the magnitude of the impulse on the ball?',
     '[{"key":"A","text":"0 N s"},{"key":"B","text":"2 N s"},{"key":"C","text":"4 N s"},{"key":"D","text":"8 N s"}]'::jsonb,
     'C', NULL,
     'Impulse equals change in momentum: 0 - (1 kg)(4 m/s) = -4 kg m/s. The magnitude is 4 N s.', FALSE),
    ('mech-u3-fall-speed', 'ap-physics-c-mech', 3, 'energy-conservation', 1350, 'frq_checkpoint',
     'An object is released from rest from a height of 5 m. Using g = 10 m/s^2 and ignoring air resistance, find its speed just before impact in m/s.',
     NULL, NULL, '["10"]'::jsonb,
     'Conserve energy: m g h = (1/2) m v^2, so v = sqrt(2 g h) = sqrt(2 * 10 * 5) = sqrt(100) = 10 m/s.', TRUE),

    ('em-u1-point-charge-field', 'ap-physics-c-em', 1, 'electric-field', 1300, 'mcq',
     'A point charge of 2 microcoulombs is 0.5 m from a point in vacuum. Using k = 9e9 N m^2 / C^2, what is the electric field magnitude?',
     '[{"key":"A","text":"3.6e4 N/C"},{"key":"B","text":"7.2e4 N/C"},{"key":"C","text":"1.8e5 N/C"},{"key":"D","text":"3.6e5 N/C"}]'::jsonb,
     'B', NULL,
     'Use E = k q / r^2 = (9e9)(2e-6) / (0.5)^2 = 1.8e4 / 0.25 = 7.2e4 N/C.', FALSE),
    ('em-u3-resistor-power', 'ap-physics-c-em', 3, 'electric-power', 1150, 'mcq',
     'A 10 ohm resistor carries a current of 2 A. What power is dissipated by the resistor?',
     '[{"key":"A","text":"20 W"},{"key":"B","text":"40 W"},{"key":"C","text":"80 W"},{"key":"D","text":"200 W"}]'::jsonb,
     'B', NULL,
     'Use P = I^2 R = (2 A)^2 (10 ohm) = 4 * 10 = 40 W.', FALSE),
    ('em-u2-capacitor-charge', 'ap-physics-c-em', 2, 'capacitance', 1350, 'frq_checkpoint',
     'A 2 microfarad capacitor is connected across a 10 V battery. Find the stored charge in coulombs.',
     NULL, NULL, '["2e-5","20e-6","0.00002","2*10^-5"]'::jsonb,
     'Use Q = C V = (2e-6 F)(10 V) = 2e-5 C.', TRUE),

    ('p1-u1-acceleration', 'ap-physics-1', 1, 'kinematics', 1050, 'mcq',
     'A car starts from rest and reaches 20 m/s in 4 s with constant acceleration. What is the acceleration?',
     '[{"key":"A","text":"2.5 m/s^2"},{"key":"B","text":"4 m/s^2"},{"key":"C","text":"5 m/s^2"},{"key":"D","text":"80 m/s^2"}]'::jsonb,
     'C', NULL,
     'Acceleration is the change in velocity divided by the time interval: 20 m/s / 4 s = 5 m/s^2.', FALSE),
    ('p1-u2-horizontal-acceleration', 'ap-physics-1', 2, 'forces', 1200, 'mcq',
     'A 2 kg block on a frictionless surface is pulled by a 10 N force at 60 degrees above the horizontal. What is the horizontal acceleration?',
     '[{"key":"A","text":"2.5 m/s^2"},{"key":"B","text":"4.33 m/s^2"},{"key":"C","text":"5 m/s^2"},{"key":"D","text":"10 m/s^2"}]'::jsonb,
     'A', NULL,
     'The horizontal force is 10 cos(60) = 5 N. Use a = F / m = 5 N / 2 kg = 2.5 m/s^2.', FALSE),

    ('pre-u1-inverse', 'ap-precalculus', 1, 'inverse-functions', 1000, 'mcq',
     'If f(x) = 2x + 1, what is f inverse of 7?',
     '[{"key":"A","text":"2"},{"key":"B","text":"3"},{"key":"C","text":"4"},{"key":"D","text":"7"}]'::jsonb,
     'B', NULL,
     'Solve 2x + 1 = 7. Subtract 1 and divide by 2 to get x = 3.', FALSE),
    ('pre-u4-sine', 'ap-precalculus', 3, 'unit-circle', 1100, 'mcq',
     'What is sin(pi/6)?',
     '[{"key":"A","text":"0"},{"key":"B","text":"1/2"},{"key":"C","text":"sqrt(2)/2"},{"key":"D","text":"sqrt(3)/2"}]'::jsonb,
     'B', NULL,
     'On the unit circle, the angle pi/6 has sine value 1/2.', FALSE),

    ('stat-u4-independent-events', 'ap-statistics', 4, 'probability', 1100, 'mcq',
     'Events A and B are independent with P(A) = 0.5 and P(B) = 0.2. What is P(A and B)?',
     '[{"key":"A","text":"0.1"},{"key":"B","text":"0.3"},{"key":"C","text":"0.4"},{"key":"D","text":"0.7"}]'::jsonb,
     'A', NULL,
     'For independent events, P(A and B) = P(A) P(B) = (0.5)(0.2) = 0.1.', FALSE),
    ('stat-u5-sampling-mean', 'ap-statistics', 5, 'sampling-distributions', 1200, 'mcq',
     'The sampling distribution of the sample mean has a mean that is best described as which of the following?',
     '[{"key":"A","text":"Smaller than the population mean"},{"key":"B","text":"Larger than the population mean"},{"key":"C","text":"Equal to the population mean"},{"key":"D","text":"Unrelated to the population mean"}]'::jsonb,
     'C', NULL,
     'The sample mean is an unbiased estimator, so the mean of its sampling distribution equals the population mean.', FALSE),

    ('csa-u1-integer-division', 'ap-csa', 1, 'integer-division', 950, 'mcq',
     'In Java, what is the value of 7 / 2 when both operands are int values?',
     '[{"key":"A","text":"3"},{"key":"B","text":"3.5"},{"key":"C","text":"4"},{"key":"D","text":"A compile error occurs"}]'::jsonb,
     'A', NULL,
     'Java integer division truncates toward zero, so 7 / 2 evaluates to 3.', FALSE),
    ('csa-u4-loop-sum', 'ap-csa', 4, 'for-loops', 1150, 'mcq',
     'What is the value of sum after this loop? int sum = 0; for (int i = 1; i <= 3; i++) { sum += i; }',
     '[{"key":"A","text":"3"},{"key":"B","text":"5"},{"key":"C","text":"6"},{"key":"D","text":"10"}]'::jsonb,
     'C', NULL,
     'The loop adds 1 + 2 + 3, which equals 6.', FALSE),

    ('csp-u2-binary', 'ap-csp', 2, 'binary-numbers', 950, 'mcq',
     'What is the decimal value of the binary number 1010?',
     '[{"key":"A","text":"8"},{"key":"B","text":"10"},{"key":"C","text":"12"},{"key":"D","text":"16"}]'::jsonb,
     'B', NULL,
     'The place values are 8, 4, 2, and 1. Binary 1010 is 8 + 2 = 10.', FALSE),
    ('csp-u3-loops', 'ap-csp', 3, 'control-flow', 1050, 'mcq',
     'Which programming construct repeats a block of statements while a condition is true?',
     '[{"key":"A","text":"Variable declaration"},{"key":"B","text":"For loop"},{"key":"C","text":"Comment"},{"key":"D","text":"String literal"}]'::jsonb,
     'B', NULL,
     'A for loop is a repetition structure, while the other choices are not loops.', FALSE),

    ('chem-u1-moles-water', 'ap-chemistry', 1, 'moles', 1000, 'mcq',
     'How many moles are in 18 g of water? The molar mass of water is 18 g/mol.',
     '[{"key":"A","text":"0.5 mol"},{"key":"B","text":"1 mol"},{"key":"C","text":"2 mol"},{"key":"D","text":"18 mol"}]'::jsonb,
     'B', NULL,
     'Moles equal mass divided by molar mass: 18 g / 18 g/mol = 1 mol.', FALSE),
    ('chem-u8-ph', 'ap-chemistry', 8, 'acids-bases', 1100, 'mcq',
     'What is the pH of a 0.01 M HCl solution?',
     '[{"key":"A","text":"1"},{"key":"B","text":"2"},{"key":"C","text":"7"},{"key":"D","text":"12"}]'::jsonb,
     'B', NULL,
     'HCl is a strong acid, so [H+] = 0.01 M. The pH is -log(0.01) = 2.', FALSE),
    ('chem-u1-moles-naoh', 'ap-chemistry', 1, 'moles', 1100, 'frq_checkpoint',
     'How many moles are in 4 g of NaOH? The molar mass of NaOH is 40 g/mol.',
     NULL, NULL, '["0.1"]'::jsonb,
     'Use moles = mass / molar mass = 4 g / 40 g/mol = 0.1 mol.', TRUE),

    ('bio-u1-water-property', 'ap-biology', 1, 'water-properties', 1050, 'mcq',
     'Which property of water allows it to absorb a large amount of heat with little temperature change?',
     '[{"key":"A","text":"Low specific heat"},{"key":"B","text":"High specific heat"},{"key":"C","text":"Low adhesion"},{"key":"D","text":"High density as a solid"}]'::jsonb,
     'B', NULL,
     'Hydrogen bonds make water resistant to temperature change, which is a high specific heat.', FALSE),
    ('bio-u3-atp', 'ap-biology', 3, 'cellular-respiration', 1200, 'mcq',
     'In aerobic cellular respiration, most ATP is produced during which stage?',
     '[{"key":"A","text":"Glycolysis"},{"key":"B","text":"Krebs cycle"},{"key":"C","text":"Oxidative phosphorylation"},{"key":"D","text":"Fermentation"}]'::jsonb,
     'C', NULL,
     'The electron transport chain and chemiosmosis produce the largest share of ATP during oxidative phosphorylation.', FALSE),

    ('apush-u3-federalist', 'ap-us-history', 3, 'ratification', 1100, 'mcq',
     'The Federalist Papers were written primarily to do which of the following?',
     '[{"key":"A","text":"Oppose the Constitution"},{"key":"B","text":"Support ratification of the Constitution"},{"key":"C","text":"Support the Articles of Confederation"},{"key":"D","text":"Call for independence from Britain"}]'::jsonb,
     'B', NULL,
     'Alexander Hamilton, James Madison, and John Jay wrote the Federalist Papers to persuade readers to ratify the Constitution.', FALSE),
    ('apush-u5-13th', 'ap-us-history', 5, 'reconstruction', 1100, 'mcq',
     'Which amendment abolished slavery in the United States?',
     '[{"key":"A","text":"13th Amendment"},{"key":"B","text":"14th Amendment"},{"key":"C","text":"15th Amendment"},{"key":"D","text":"19th Amendment"}]'::jsonb,
     'A', NULL,
     'The 13th Amendment abolished slavery. The 14th and 15th Amendments addressed citizenship and voting rights.', FALSE),

    ('wh-u1-neolithic', 'ap-world-history', 1, 'neolithic-revolution', 1000, 'mcq',
     'The Neolithic Revolution is best described as the transition to which of the following?',
     '[{"key":"A","text":"Settled agriculture"},{"key":"B","text":"Iron tools"},{"key":"C","text":"Written law"},{"key":"D","text":"Maritime trade"}]'::jsonb,
     'A', NULL,
     'The Neolithic Revolution was the shift from hunting and gathering to settled farming communities.', FALSE),
    ('wh-u4-columbian-exchange', 'ap-world-history', 4, 'columbian-exchange', 1150, 'mcq',
     'The Columbian Exchange resulted in which of the following in the Americas?',
     '[{"key":"A","text":"Introduction of horses by Europeans"},{"key":"B","text":"Introduction of potatoes to Europe only"},{"key":"C","text":"End of Atlantic trade"},{"key":"D","text":"Decline of all indigenous crops"}]'::jsonb,
     'A', NULL,
     'Europeans brought horses to the Americas as part of the Columbian Exchange.', FALSE),

    ('psych-u2-reuptake', 'ap-psychology', 2, 'neurotransmitters', 1050, 'mcq',
     'Reuptake is the process by which which of the following occurs?',
     '[{"key":"A","text":"A neurotransmitter is broken down in the synapse"},{"key":"B","text":"A neurotransmitter is reabsorbed by the sending neuron"},{"key":"C","text":"A neuron fires an action potential"},{"key":"D","text":"A hormone enters the bloodstream"}]'::jsonb,
     'B', NULL,
     'Reuptake removes neurotransmitter from the synapse by reabsorbing it into the presynaptic sending neuron.', FALSE),
    ('psych-u3-classical', 'ap-psychology', 3, 'classical-conditioning', 1150, 'mcq',
     'In classical conditioning, a conditioned stimulus comes to produce a conditioned response after being paired with which of the following?',
     '[{"key":"A","text":"An unconditioned stimulus"},{"key":"B","text":"A neutral response"},{"key":"C","text":"An operant behavior"},{"key":"D","text":"A reinforcer"}]'::jsonb,
     'A', NULL,
     'A neutral stimulus becomes a conditioned stimulus after repeated pairing with an unconditioned stimulus.', FALSE),

    ('macro-u3-ad-shift', 'ap-macroeconomics', 3, 'aggregate-demand', 1100, 'mcq',
     'An increase in consumer spending will, in the short run, shift which curve and in which direction?',
     '[{"key":"A","text":"Aggregate demand right"},{"key":"B","text":"Aggregate demand left"},{"key":"C","text":"Aggregate supply right"},{"key":"D","text":"Aggregate supply left"}]'::jsonb,
     'A', NULL,
     'Consumer spending is a component of aggregate demand, so an increase shifts aggregate demand to the right.', FALSE),
    ('macro-u4-expansionary', 'ap-macroeconomics', 4, 'monetary-policy', 1200, 'mcq',
     'Which of the following is an expansionary monetary policy action?',
     '[{"key":"A","text":"Raise the discount rate"},{"key":"B","text":"Sell government bonds"},{"key":"C","text":"Lower the reserve requirement"},{"key":"D","text":"Increase income taxes"}]'::jsonb,
     'C', NULL,
     'Lowering the reserve requirement increases the money supply and is expansionary. The other choices are contractionary.', FALSE),

    ('micro-u2-law-of-demand', 'ap-microeconomics', 2, 'demand', 1050, 'mcq',
     'According to the law of demand, when the price of a good rises, the quantity demanded does which of the following?',
     '[{"key":"A","text":"Increases"},{"key":"B","text":"Decreases"},{"key":"C","text":"Stays the same"},{"key":"D","text":"Becomes infinite"}]'::jsonb,
     'B', NULL,
     'The law of demand states an inverse relationship between price and quantity demanded, all else equal.', FALSE),
    ('micro-u3-price-taker', 'ap-microeconomics', 3, 'perfect-competition', 1100, 'mcq',
     'A firm in a perfectly competitive market is best described as which of the following?',
     '[{"key":"A","text":"A price maker"},{"key":"B","text":"A price taker"},{"key":"C","text":"A monopoly"},{"key":"D","text":"A cartel"}]'::jsonb,
     'B', NULL,
     'Perfectly competitive firms cannot influence market price, so they are price takers.', FALSE),

    ('gov-u1-separation', 'ap-us-gov', 1, 'separation-of-powers', 1000, 'mcq',
     'The principle of separation of powers divides power among which of the following?',
     '[{"key":"A","text":"State governments"},{"key":"B","text":"The three branches of the national government"},{"key":"C","text":"Political parties"},{"key":"D","text":"Private corporations"}]'::jsonb,
     'B', NULL,
     'The Constitution separates national power among the legislative, executive, and judicial branches.', FALSE),
    ('gov-u2-cloture', 'ap-us-gov', 2, 'senate-procedure', 1150, 'mcq',
     'In the United States Senate, how many votes are required to invoke cloture and end a filibuster?',
     '[{"key":"A","text":"50"},{"key":"B","text":"51"},{"key":"C","text":"60"},{"key":"D","text":"67"}]'::jsonb,
     'C', NULL,
     'Cloture requires a three-fifths vote of the Senate, which is 60 votes when all 100 senators are seated.', FALSE)
ON CONFLICT (seed_key) DO NOTHING;
