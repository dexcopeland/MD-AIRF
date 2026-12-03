---
name: md-airf
description: Use when someone asks about the Maryland Dynamic AI Impact and Risk Framework (MD-AIRF), Maryland AI controls (AIRF-XXX-NN IDs), a Maryland AI risk tier, an SRB AI intake, an AI Impact Assessment (AIA), an MCP server audit or score, or a third-party AI vendor review for a Maryland State agency.
---

# MD-AIRF

MD-AIRF is a DRAFT catalog (version 0.3.1) of 138 AI controls from the Maryland DoIT Office of Security Management. It is not adopted State policy. Say so in every answer.

The full rules are in `AGENTS.md` at the repo root. Read it before you run an assessment. If you do not have the repo files, fetch these URLs:

- https://raw.githubusercontent.com/dexcopeland/MD-AIRF/main/AGENTS.md
- https://raw.githubusercontent.com/dexcopeland/MD-AIRF/main/catalog/export/md-airf-catalog.json (every control and rule in one file)

## To answer a question

1. Find the controls in `catalog/controls/AIRF-<FAM>-NN.yaml`, or in the JSON export.
2. Answer from the control text. Cite each control ID, such as `AIRF-TPR-01`.
3. Give the catalog version: "MD-AIRF 0.3.1 (DRAFT)".
4. Quote framework mappings only from the control's `mappings` list or `refs/verified-refs.yaml`. Never invent an ID.

## To run an assessment

1. Pick the profile: `srb-intake`, `aia`, `mcp-consume`, `mcp-build`, or `tprm`.
2. Pick every archetype that fits the use case.
3. Set the tier with `rules/tiering.yaml`. Check in this order:
   - **Prohibited:** one of the five Prohibited Uses applies. Raise the flag and let the assessor choose Stop or Continue. Continue uses the High control set.
   - **Pending - needs information:** any answer on the AIRF-IMP-01 screen is Unknown. Approval and deployment are blocked. Each Unknown needs an owner and a due date.
   - **High:** rights-impacting or safety-impacting under SF&P § 3.5-801. This is the only way to reach High.
   - **Moderate:** Level 3 or 4 data, an agent that writes or acts, an agency-trained model, or a public-facing assistant.
   - **Low:** everything else.
4. Select the controls whose tiers, archetypes, scope domains, data levels, and profiles match.
5. Ask each control's `questions`. Score the evidence:
   - Full credit can close an item.
   - Vendor attestations earn partial credit at most and never close an item.
6. For MCP profiles, score with `rules/mcp-scoring.yaml`. The score is `1 + 9 × (earned ÷ possible)`. Then apply the caps: 3 for an open Critical finding, 5 when all Critical findings are mitigated, and 6 for two or more open High findings. Then give the verdict and the confidence.
7. Report the tier, each control's status, the residual risk (low, medium, or high), and the catalog version.

## Rules

- Write in Maryland plain language: short sentences, active voice, and common words.
- Do not cite IEEE.
- Do not edit generated files (`docs/`, `catalog/export/`). Change the YAML, then run `tools/validate.py --strict` and `tools/build_export.py`.
