# AGENTS.md: how AI agents should use MD-AIRF

This file tells AI agents and coding assistants how to read and use this repo. It is the main guide. `CLAUDE.md`, `.github/copilot-instructions.md`, `llms.txt`, and `skills/md-airf/SKILL.md` all point here.

## What MD-AIRF is

MD-AIRF is the **Maryland Dynamic AI Impact and Risk Framework**. It is one catalog of controls that every AI assessment in the State draws from:

- SRB AI intake (a short screen);
- the AI Impact Assessment (AIA);
- MCP server audits, both for servers the State connects to and servers an agency builds;
- third-party (vendor) AI risk reviews.

"Dynamic" means rules pick which controls apply to each use case, based on its risk tier and its type of AI.

**Status: DRAFT, catalog 0.3.1.** There are 138 controls in 28 families, and every control is `status: draft`. MD-AIRF is not adopted State policy. It is an assessment method from the DoIT Office of Security Management (OSM). It puts the DoIT Responsible AI Policy and Maryland Code, State Finance and Procurement (SF&P) § 3.5-803 into practice. It is not a new standard. Always tell the user this when you give answers from it.

## Repo layout

| Path | What it holds |
|---|---|
| `catalog/catalog.yaml` | Catalog name, version, and release approver. Read `version` first. |
| `catalog/families.yaml` | The 28 control families: prefix, purpose, NIST AI RMF functions, and profiles |
| `catalog/controls/AIRF-<FAM>-NN.yaml` | One control per file. **This is the source of truth.** |
| `catalog/export/md-airf-catalog.json` | Every control, family, rule, and verified reference in one JSON file. It is generated. |
| `rules/applicability.md` | How tiers, archetypes, profiles, and evidence credit work, in plain language |
| `rules/tiering.yaml` | Tier rules in machine-readable form |
| `rules/mcp-scoring.yaml` | The MCP 1 to 10 safety score: weights, caps, confidence, verdicts, and limited pilots |
| `rules/critical-infrastructure.yaml` | The 16 CISA sectors plus State critical government operations |
| `refs/verified-refs.yaml` | Every framework ID that was checked against its source |
| `schema/` | JSON Schema (in YAML) for controls and for tier screen records |
| `examples/screens/` | Sample tier screen records |
| `docs/catalog.md`, `docs/catalog.docx` | The readable catalog. It is generated. |
| `tools/` | The validator, the export and docs builders, and the AICM checker |

## How to answer questions from the catalog

1. Read `catalog/catalog.yaml` and note the version.
2. Find the controls that fit. Search `catalog/controls/` by family prefix, title, or `statement`. Or load `catalog/export/md-airf-catalog.json`.
3. Answer from the control text. Do not answer from memory.
4. Cite each control by its ID, such as `AIRF-GOV-01`. Cite a question or objective by its full ID, such as `AIRF-GOV-01.q1`.
5. Say which catalog version you used, such as "MD-AIRF 0.3.1 (DRAFT)".
6. When you cite a framework mapping, copy it from the control's `mappings` list. Give its `relationship` label too.

Each control has:

- `statement`: what the agency must do, in plain language. It starts with "Your agency must".
- `applicability`: the tiers, archetypes, and scope domains it applies to.
- `profiles` and `lifecycle_phases` (design, build, pre-deployment, operate).
- `assessment_objectives`: precise wording for auditors.
- `questions`: what to ask the person filling out the assessment.
- `evidence`: what proves the control, and how much credit it earns.
- `severity`: a level and, for MCP controls, whether it counts in the score.
- `mappings`: links to other frameworks.

## How to run an assessment

Pick the profile first. A control applies only when the profile is in its `profiles` list.

| Profile | Use it for | What it asks |
|---|---|---|
| `srb-intake` | The first screen for a new AI use case | Only the screening controls. It takes about 10 to 15 minutes, with 20 questions at most. |
| `aia` | The AI Impact Assessment, the gate before deployment | The full set for the tier, filtered by archetype and scope |
| `mcp-consume` | An MCP server the State would connect to | The MCP families (MPV, MTL, MAU, MEP, MDF, MTH, MSC, MHE) and agent controls |
| `mcp-build` | An MCP server an agency builds | The MCP build families (MBT, MBS, MBK, MBR, MBA, MBL, MBD) and the shared ones |
| `tprm` | A vendor's AI product | The vendor evidence controls (TPR, SAS, and parts of IMP and DAT) |

Then follow these steps:

1. **Set the archetypes.** Pick every one that fits. A use case can have more than one:
   - `vendor-embedded-ai-feature`
   - `genai-assistant`
   - `rag-agency-data`
   - `agent-tools-mcp`
   - `cloud-hosted-model`
   - `agency-trained-model`
   - `agency-built-mcp-server`
2. **Set the tier** with the tier rules below.
3. **Select the controls.** A control applies when all of these are true (see `rules/applicability.md` section 3):
   - The tier is in `applicability.tiers`.
   - Its archetypes include `any`, or include one of the use case's archetypes.
   - Its scope domains include `any`, or include one of the use case's scope domains.
   - The use case's data level is in `data_levels`, or the control has no `data_levels`.
   - The profile is in `profiles`.
4. **Ask only the open controls.** Each use case has one record. Answers carry forward from intake to the AIA and to MCP audits.
5. **Score the evidence.** Full credit can close an item. Partial credit counts but cannot close it. Vendor attestations and vendor documents earn partial credit at most. They never close an item.
6. **Report** the tier, the status of each control, the catalog version, and the residual risk: low, medium, or high. High residual risk needs sign-off from the agency head, with DoIT concurrence (AIRF-GOV-05).

## Tier rules

The source is `rules/tiering.yaml`. The first rule that applies sets the tier, in this order:

1. **Prohibited.** The screen finds one of the five Prohibited Uses in the Responsible AI Policy v1.0. They are quoted in `rules/tiering.yaml`.
   - Raise a "Prohibited use detected" flag and record the reason.
   - The assessor chooses **Stop** or **Continue**. Stop sends the record to DoIT for review. Continue runs the full High control set to give reviewers more context.
   - Nobody can approve or deploy the use case while the flag is open.
2. **Pending - needs information.** At least one answer on the high-risk screen (AIRF-IMP-01) is Unknown.
   - Unknown never turns into High. This follows the Implementation Guidance's "consult with DoIT" path.
   - Nobody can approve or deploy the use case, and the full high-risk assessment does not start.
   - Each Unknown gets a follow-up item with an owner and a due date.
   - Choose baseline controls at Moderate if any floor trigger applies, and at Low if none does.
   - Run the screen again once every Unknown has an answer.
3. **High.** Only the statutory test sets High. The use case is rights-impacting under SF&P § 3.5-801(g) or safety-impacting under § 3.5-801(h). Every screen field is required. The answers are Yes, No, or Unknown. Any Yes makes the use case High.
4. **Moderate.** It is not High, and at least one floor trigger applies:
   - Level 3 or Level 4 data. This differs from the Responsible AI Policy v1.0 on purpose, until a policy update is adopted.
   - An agent can write data or take actions outside the AI app.
   - The agency trains or fine-tunes the model.
   - Members of the public use the AI assistant directly.
5. **Low.** Everything else.

## MCP scoring

The source is `rules/mcp-scoring.yaml`. It applies to the `mcp-consume` and `mcp-build` profiles.

- **Score:** `1 + 9 × (earned ÷ possible)`, rounded half up to a whole number from 1 to 10. A higher score is safer.
  - Only controls with `severity.mcp_scoring.in_scope: true` count.
  - The weights are Critical 4, High 3, Medium 2, and Low 1.
  - The credit is pass 1, partial 0.5, fail 0, and unverified 0. Drop "not applicable" from both sums.
- **Caps.** Apply every cap that fits. The lowest cap wins:
  - An open Critical finding that is not mitigated caps the score at 3.
  - Critical findings that are all mitigated cap it at 5. Mitigated means an admin-enforced Deny or a verified compensating control.
  - Two or more open High findings cap it at 6.
- **Reviewer adjustment:** −1, 0, or +1, with a written reason. It cannot raise the score above a cap.
- **Verdicts:**
  - 7 to 10: Approve with standard controls.
  - 5 to 6: Approve with conditions.
  - 4: Limited pilot. This needs an approved pilot plan (AIRF-GOV-02), Level 1 or test data only, and 90 days at most.
  - 1 to 3: Not approved.
  - An open, unmitigated Critical finding always means Not approved. OSM makes the final decision.
- **Confidence:** High, Medium, or Low. Always report it next to the score. The 25 percent threshold for Low is still DRAFT.
- **Data level:** set apart from the score. The score never sets the data level.

## Rules for agents

- **Never invent a mapping ID.** Use only refs from a control's `mappings` or from `refs/verified-refs.yaml`. If you cannot find an ID there, say it is not verified. When editing, write `ref: "TODO: <what to check>"` with `verified: false`.
- **Cite AICM with its version**, such as "CSA AICM 1.1.1 GRC-06". The IDs changed between 1.0.3 and 1.1.0.
- **No IEEE references.** IEEE is out of scope.
- **Cite control IDs** in every answer that relies on the catalog.
- **Pin the catalog version.** Every assessment records the version it was scored against. A new release does not change past results.
- **Use Maryland plain language** when you write controls or answers. Write short sentences in active voice, and use "Your agency must" in statements. Avoid words like "utilize", "leverage", "shall", and "in order to". The validator lists the banned words.
- **Do not edit generated files by hand.** These are `docs/catalog.md`, `docs/catalog.docx`, and `catalog/export/md-airf-catalog.json`. Change the YAML, then rebuild.
- **It is a draft.** Do not present MD-AIRF as adopted State policy. Only Dex-Xavier Copeland (DoIT OSM) approves releases. `released` stays `null` in `catalog/catalog.yaml` until he signs off.

## Validate and rebuild

```bash
python3 -m venv .venv && .venv/bin/pip install -r tools/requirements.txt
.venv/bin/python tools/validate.py --strict   # must pass with 0 errors and 0 warnings
.venv/bin/python tools/build_export.py        # rebuild catalog/export/md-airf-catalog.json
.venv/bin/python tools/build_docs.py          # rebuild docs/catalog.md
```

When you change a control:

1. Keep its ID, family, and file name the same.
2. Bump the version in `catalog/catalog.yaml`:
   - MAJOR when a control is removed or its meaning changes;
   - MINOR when a control or family is added;
   - PATCH for a wording fix that keeps the meaning.
3. Run all three commands above.
4. Commit the YAML and the generated files together.
