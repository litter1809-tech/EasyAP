-- Spread the first 120 visual diagram questions across Elo 1200-1350 so normal
-- practice sessions naturally surface diagrams at every skill level (while keeping
-- all 400 vis2/vis3 diagram questions at Elo 1450-1750).
UPDATE public.questions
SET elo_rating = 1200 + (abs(hashtext(seed_key)) % 4) * 50
WHERE image_url IS NOT NULL
  AND seed_key LIKE '%-vis-%';
