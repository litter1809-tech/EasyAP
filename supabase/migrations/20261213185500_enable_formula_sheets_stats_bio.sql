-- Enable official AP formula sheets for AP Statistics and AP Biology.
UPDATE public.courses
SET has_formula_sheet = TRUE
WHERE slug IN ('ap-statistics', 'ap-biology');
