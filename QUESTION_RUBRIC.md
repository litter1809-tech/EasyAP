# EasyAP Question-Generating Rubric

Canonical specification for generating and validating original, CED-aligned AP questions for `public.questions`.

## 1. Schema & Difficulty Bands

Every row in `public.questions` must satisfy `supabase/migrations/20261211172108_easyap_wave1.sql`:

- `seed_key`: unique stable slug `<course>-u<unit>-<topic>-<nn>` (e.g., `ab-u3-implicit-04`).
- `course_slug`: valid slug from `public.courses`.
- `unit_number`: integer matching `courses.unit_titles` for that course.
- `topic_tag`: lowercase kebab-case CED topic slug.
- `elo_rating`: integer in `800..1900`, aligned to `scoring.target_rating_for_accuracy`:
  - `950–1150`: Foundations / 1-step recall or direct rule application.
  - `1200–1300`: Exam-standard application.
  - `1350–1500`: Hard / multi-step / trap-heavy (AP 4–5 band).
  - `1550–1650`: Stretch / multi-concept synthesis (AP 5 ceiling).
- `question_type`:
  - `mcq` / `stimulus_mcq`: 4 distinct choices (`A..D`) in `choices_json`, `correct_answer` in `A|B|C|D`, `accepted_answers_json = NULL`.
  - `frq_checkpoint`: `accepted_answers_json` non-empty JSON array of SymPy-parseable exact strings, `choices_json = NULL`, `correct_answer = NULL`.
- `explanation_steps_md`: **Sentence 1 must be a standalone Core Takeaway** (<= 220 chars; extracted by `ui_theme.render_explanation`), followed by concise solution steps.
- `sympy_verified`: `TRUE` only when verified programmatically by SymPy (`scoring.check_frq_answer` / symbolic check).

## 2. Course-Family Standards

- **Math (`ap-calc-ab`, `ap-calc-bc`, `ap-precalculus`, `ap-statistics`):** Mix `mcq`, `stimulus_mcq` (tables), and `frq_checkpoint`. Every computed answer SymPy-verified. Distractors must represent real algebraic/conceptual traps (sign error, missing chain-rule factor, swapped limits, wrong theorem condition).
- **Physics & Chem (`ap-physics-c-mech`, `ap-physics-c-em`, `ap-physics-1`, `ap-chemistry`):** Explicit constants and units in prompt; dimensional check + SymPy verification. FRQ prompts must state `"numeric value only, no units"`.
- **CS (`ap-csa`, `ap-csp`):** Code in backticks. CSA uses strict Java AP subset; CSP uses AP pseudocode/binary/protocols/data.
- **Biology (`ap-biology`):** Experimental/data `stimulus_mcq` and perturbation reasoning; no pure vocab above Elo `1150`.
- **History & Gov (`ap-us-history`, `ap-world-history`, `ap-us-gov`):** Short 2–4 sentence original/public-domain stimulus testing causation, comparison, CCOT, or precedent.
- **Social Sciences (`ap-psychology`, `ap-macroeconomics`, `ap-microeconomics`):** Scenario/research-method application (Psych); curve-shift logic + SymPy-verified numeric `frq_checkpoint` (Econ).

## 3. Automated Quality Gates (Required Before `db push`)

1. **100% original** CED-aligned wording (zero copied College Board items).
2. **Balanced answer keys:** A/B/C/D each within 20–30% of MCQs; no "longest choice = correct" bias.
3. **Clean rendering:** `ui_theme.plain_math(choice["text"])` leaves no raw LaTeX commands (`\frac`, `\sqrt`, `\\`).
4. **FRQ check:** Every `frq_checkpoint` passes `scoring.check_frq_answer(a, accepted)` for every accepted answer and rejects a perturbed wrong value.
5. **No duplicate prompts or duplicate choices** within any question or batch.
