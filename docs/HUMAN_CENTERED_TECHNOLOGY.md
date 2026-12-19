# Human-Centered Technology in this project

Akshay's minor is **Human-Centered Technology (HCT)** — designing
technology around people's needs, abilities and context, not just
around what the model can compute. AQI is a perfect HCT problem: the
same number, 132, means "fine" for a healthy adult and "stay indoors"
for a child with asthma. A dashboard that only shows a number and a
colour has failed the human.

## HCT principles applied

### 1. Personalised guidance, not one-size-fits-all
"Advice for:" selector — Everyone / Children / Older adults / Asthma &
heart patients / Outdoor workers & athletes. Each group gets different
thresholds and concrete actions (shorten play, reschedule heavy work,
follow your doctor's action plan), because risk is not evenly shared.

### 2. Explainability in plain language
Every city view answers **"Why this AQI?"** — the dominant pollutant,
its actual concentration, and what it does to the body, in words a
non-technical parent can act on. No unexplained scores.

### 3. Accessibility by default
- Larger-text toggle; visible keyboard focus; `aria-live` advice region
  for screen readers; `prefers-reduced-motion` respected.
- Colour is never the only signal — category name and advice are
  always shown as text next to the colour.

### 4. Trust through transparency
- Data source and its limits are stated on the page and in
  DATA_SOURCES.md (CAMS model estimate vs CPCB station readings).
- Model metrics are published with the baseline they must beat, and
  weak spots (+24h skill) are stated, not hidden.
- Build-in-public log records failures and decisions, not only wins.

### 5. Designed for the Indian context
Indian NAQI categories (not US/EU AQI), IST everywhere, health advice
that mentions N95 masks, morning walks and school sports — the actual
decisions people make with this data. Hindi UI is on the roadmap.

## HCT evaluation checklist (per release)

- [ ] Can a first-time user answer "is it safe for my child to play
      outside?" within 10 seconds?
- [ ] Is every number explained in plain language?
- [ ] Does it work with keyboard only, screen reader, large text?
- [ ] Are limitations visible where the number is shown?
- [ ] Feedback path open (GitHub issues) and answered?
