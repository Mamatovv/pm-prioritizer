# PM Prioritizer

A terminal tool for scoring and ranking product features using the three most common PM prioritization frameworks: **RICE**, **ICE**, and **MoSCoW**.

No dependencies. Pure Python 3.

## Frameworks

| Framework | Formula | Best for |
|-----------|---------|----------|
| **RICE** | (Reach × Impact × Confidence) / Effort | Comparing features with clear reach/effort data |
| **ICE** | (Impact × Confidence × Ease) / 10 | Quick gut-check scoring when data is limited |
| **MoSCoW** | Must / Should / Could / Won't | Stakeholder alignment and scope negotiation |

## Usage

```bash
python3 prioritizer.py
```

### Workflow

1. Press `[a]` to add a feature and choose which framework(s) to apply
2. Features are ranked by RICE score (highest first) in the table
3. Export results to CSV or JSON when ready

### RICE inputs

- **Reach** — estimated users affected per quarter
- **Impact** — 3 (massive) / 2 (high) / 1 (medium) / 0.5 (low) / 0.25 (minimal)
- **Confidence** — 0–100% confidence in your estimates
- **Effort** — total person-weeks to ship

### ICE inputs

Each scored 1–10:
- **Impact** — how much will it move the needle?
- **Confidence** — how sure are you?
- **Ease** — how easy is it to ship?

### MoSCoW categories

- **Must** — non-negotiable, ship this sprint
- **Should** — important, not critical
- **Could** — nice to have if capacity allows
- **Won't** — explicitly out of scope (for now)

## Export

Results can be exported as:
- `pm_features_YYYYMMDD_HHMMSS.csv` — for spreadsheets / sharing with stakeholders
- `pm_features_YYYYMMDD_HHMMSS.json` — for further processing or integration

## Example

```
══════════════════════════════════════════════════════════════
  PM Prioritizer
══════════════════════════════════════════════════════════════
  Frameworks: RICE · ICE · MoSCoW

────────────────────────────────────────────────────────────
  #   Feature                    RICE      ICE  MoSCoW
────────────────────────────────────────────────────────────
  1   Payment retry logic      480.00     8.10  Must
  2   Dark mode                 60.00     6.00  Could
  3   CSV export                45.00     4.50  Should
────────────────────────────────────────────────────────────
```

## Why this exists

Prioritization is one of the hardest parts of product management. This tool makes it easy to apply a consistent, transparent framework across your backlog — and export the results for stakeholder conversations.
