-- Fix pre-u2-inv-rat-10 distractor (removed SymPy zoo)
INSERT INTO public.questions
    (seed_key, course_slug, unit_number, topic_tag, elo_rating, question_type,
     prompt_md, choices_json, correct_answer, accepted_answers_json,
     explanation_steps_md, sympy_verified)
VALUES
    ('pre-u2-inv-rat-10', 'ap-precalculus', 2, 'inverse-functions', 1500, 'mcq', 'Let $f(x) = \frac{3 x + 5}{x - 4}$. Find $f^{-1}(5)$.', '[{"key": "A", "text": "2/25"}, {"key": "B", "text": "25/2"}, {"key": "C", "text": "20"}, {"key": "D", "text": "-25/2"}]'::jsonb, 'B', NULL, 'To find $f^{-1}(5)$, solve $f(x) = 5$ for $x$. Cross-multiplying $3 x + 5 = 5(x - 4)$ gives $x = \frac{25}{2}$.', TRUE)
ON CONFLICT (seed_key) DO UPDATE SET
    prompt_md = EXCLUDED.prompt_md,
    choices_json = EXCLUDED.choices_json,
    correct_answer = EXCLUDED.correct_answer,
    explanation_steps_md = EXCLUDED.explanation_steps_md;
