# MD-AIRF: Maryland Dynamic AI Impact and Risk Framework

> **DRAFT 0.3.1. This is not adopted State of Maryland policy.** It has 138 draft controls in 28 families. Dex-Xavier Copeland (DoIT Office of Security Management) will refine it as more information comes in. Nothing here is DoIT policy until it is formally released. See [Open items before 1.0.0](#open-items-before-100).

Maryland AI Impact and Risk Framework for various assessments.

<details><summary>Version history</summary>

- 0.2.0 applies Dex's decisions of 2026-12-02 on scoring, limited pilots, Moderate floor triggers, and the high-risk screen.
- 0.2.1 adds verified mappings to the Responsible AI Policy, its Implementation Guidance, the IT Acceptable Use Policy (MD-POL-203-01), and NIST SSDF 1.1.
- 0.2.2 records Dex's decisions on Unknown answers and Level 3/4 data, and maps AICM TVM-01.
- 0.2.3 verifies every AICM reference against CSA's official v1.1.1 workbook.
- 0.3.0 adds 129 controls, so the catalog now covers every family.
- 0.3.1 (2026-12-03, Dex's decision) names the Maryland Security Operations Center (SOC) as the point of contact for AI incident reports. AIRF-INC-01 now gives the channels in order (the SOC's online form, soc@maryland.gov, then 410-697-9700, option 5) and the one-hour rule. Vendor incident notices go to the SOC on the same clock. Changed: AIRF-INC-01, INC-02, INC-03, HUM-04, MAU-05, MEP-03, TPR-04, TPR-08, and GOV-02. New sources: MD-POL-209-01, MD-STD-308-IR-01, and the 2023 incident reporting requirements page.

</details>

MD-AIRF is one control catalog that every AI assessment draws from: SRB AI intake, the AI Impact Assessment (AIA) tool, MCP audits, and third-party AI risk reviews. "Dynamic" means the rules choose which controls apply to each use case, based on its risk tier and its type of AI. Each assessment then asks only the questions that fit.

## Repository layout

| Path | What it holds |
|---|---|
| `catalog/catalog.yaml` | Catalog name, version, and release approver |
| `catalog/families.yaml` | Control families: prefix, purpose, AI RMF functions, and the profiles that use each one |
| `catalog/controls/AIRF-<FAM>-NN.yaml` | One control per file |
| `schema/control.schema.yaml` | The control format, as JSON Schema 2020-12 written in YAML |
| `refs/verified-refs.yaml` | Every framework ID checked against a public source, with that source |
| `rules/applicability.md` | Tier logic, archetypes, profiles, evidence credit, and reassessment triggers |
| `rules/mcp-scoring.yaml` | The MCP 1–10 safety score: weights, caps, confidence, the verdict table, and the limited pilot rules |
| `rules/tiering.yaml` | Tier rules in machine-readable form: the high-risk screen, Unknown answers, and Moderate floor triggers |
| `schema/screen.schema.yaml` | The format for a tier screen record |
| `examples/screens/` | Sample screen records. The validator checks them against the tier rules. |
| `rules/critical-infrastructure.yaml` | The 16 CISA sectors plus State critical government operations, used by AIRF-IMP-05 |
| `tools/validate.py` | Checks every control against the schema and the catalog rules |
| `tools/check_aicm.py` | Checks AICM and AI-CAIQ refs against CSA's official workbook |
| `tools/build_docs.py` | Builds the readable catalog in `docs/` from the YAML |
| `docs/catalog.md`, `docs/catalog.docx` | Readable catalog, generated. Do not edit by hand. |
| `catalog/export/md-airf-catalog.json` | The whole catalog in one JSON file, built by `tools/build_export.py`. Do not edit by hand. |
| `AGENTS.md`, `CLAUDE.md`, `llms.txt`, `skills/md-airf/` | Guides for AI agents. See [Use with AI clients](#use-with-ai-clients). |

## Catalog at a glance (0.3.1)

138 controls in 28 families. A control can belong to more than one profile.

| Profile | Controls | Notes |
|---|---|---|
| `srb-intake` | 8 | 10 questions, about 10 to 15 minutes. The validator fails if the screen grows past 20 questions. |
| `aia` | 82 | Filtered further by tier, archetype, and scope, so a Low use case sees far fewer. |
| `mcp-consume` | 57 | MCP audit of a server the State would connect to. |
| `mcp-build` | 64 | MCP audit of a server an agency builds. Includes the shared SDL, data, and incident controls. |
| `tprm` | 31 | Third-party AI product review. |

| Family | Controls | Family | Controls | Family | Controls |
|---|---|---|---|---|---|
| GOV | 7 | AGT | 8 | MSC | 4 |
| INV | 4 | INC | 5 | MHE | 4 |
| TIR | 5 | MPV | 3 | MBT | 2 |
| IMP | 9 | MTL | 5 | MBS | 3 |
| DAT | 6 | MAU | 6 | MBK | 2 |
| HUM | 6 | MEP | 5 | MBR | 3 |
| TEV | 5 | MDF | 4 | MBA | 3 |
| TPR | 9 | MTH | 7 | MBL | 2 |
| SAS | 4 | SDL | 8 | MBD | 2 |
| MDL | 7 | | | | |

To rebuild the readable catalog: `.venv/bin/python tools/build_docs.py --docx <path to the DoIT memo template .docx>` (the `.docx` needs `python-docx`). To rebuild the JSON export: `.venv/bin/python tools/build_export.py`.

## What a control contains

Each control has these parts:

- an ID (`AIRF-<FAM>-NN`), a title, and a family;
- a statement in Maryland plain language that starts with "Your agency must";
- applicability: tiers, archetypes, and scope domains;
- profiles and lifecycle phases;
- assessment objectives, in precise auditor wording;
- one or two plain-language questions;
- acceptable evidence, with its credit (full, partial, or none);
- a severity level and an MCP scoring weight;
- framework mappings.

Each mapping carries a NIST OLIR-style relationship label: equivalent, subset, superset, or related. The label always describes the MD-AIRF control compared with the mapped item.

**Frameworks mapped:**
- CSA AI Controls Matrix (AICM) 1.1.1, verified against CSA's official workbook (dated 2026/07/13). To re-check, run `.venv/bin/python tools/check_aicm.py <workbook.xlsx>`.
- NIST AI RMF 1.0 subcategories
- NIST AI 600-1
- OWASP Top 10 for LLM Applications 2026
- OWASP Top 10 for Agentic Applications 2026
- CSA MAESTRO layers
- NIST CSF 2.0
- the MCP specification
- NIST SP 800-218 SSDF 1.1
- Maryland sources: SF&P §§ 3.5-801 to 3.5-805, the Responsible AI Policy and its Implementation Guidance, MCP Guidance Card v2.0 and the v3.0 draft, the Data Classification Policy, MD-POL-205-01, the IT Acceptable Use Policy MD-POL-203-01, the Incident Response Policy MD-POL-209-01, the Incident Response Standard MD-STD-308-IR-01, and the 2023 Cybersecurity Incident Reporting Requirements for State Government

IEEE is out of scope.

**Accuracy rule.** Mark a mapping `verified: true` only if its ID is listed in `refs/verified-refs.yaml`, with the public source where you read it. If you cannot verify an ID, write `ref: "TODO: <what to check>"` with `verified: false`. Never guess an ID. AICM IDs were renumbered between 1.0.3 and 1.1.0, so always cite them with their version.

## Run the validator

```bash
python3 -m venv .venv && .venv/bin/pip install -r tools/requirements.txt
.venv/bin/python tools/validate.py            # errors fail the run; plain-language warnings do not
.venv/bin/python tools/validate.py --strict   # warnings fail the run too
```

The validator checks these things:
- the schema;
- that the ID matches the family and the file name;
- that the family exists;
- that every verified mapping ID is in the reference list, in the right format;
- that vendor attestations never get full credit;
- plain language: banned words, sentence length, a likely passive voice, and statements and questions of the right length;
- that no IEEE references appear;
- that the srb-intake screen has 20 questions or fewer;
- that the AIRF-IMP-05 sector list matches `rules/critical-infrastructure.yaml`;
- that each screen record answers every required field, has a follow-up item for each Unknown, and records the tier the rules give.

## Versioning

The catalog uses semantic versioning (`MAJOR.MINOR.PATCH`):

| Change | Version bump |
|---|---|
| A control is removed, or its meaning changes | MAJOR |
| A control or family is added | MINOR |
| A wording fix that does not change meaning | PATCH |

- **Assessments pin a version.** Every assessment records the catalog version it was scored against. A new release does not change past results.
- **Dex approves each release.** Dex-Xavier Copeland, DoIT Office of Security Management, approves every release. `catalog.yaml` keeps `released: null` until he signs off.
- **Tools.** The AIA tool builds in a pinned catalog version, so the site stays static and runs in the browser. The MCP audit and intake bots read the YAML for a tagged version.
- **Where it lives.** This public repo on Dex's personal GitHub account holds the working draft. It may move to the Maryland GitHub Enterprise tenant later.

## Use with AI clients

The repo is set up so AI assistants can read it. `AGENTS.md` is the main guide for agents. It covers how to answer questions from the catalog, how to run each profile, the tier rules, MCP scoring, and the rules agents must follow.

| Client | How to use MD-AIRF |
|---|---|
| **Claude (Projects or Desktop)** | Add this GitHub repo to a Project with the GitHub integration. Or upload `AGENTS.md` and `catalog/export/md-airf-catalog.json` as Project files. |
| **Claude Code** | Clone the repo and run `claude` in it. `CLAUDE.md` loads `AGENTS.md`, and the `md-airf` skill is in `.claude/skills/`. To use the skill in other projects, copy `skills/md-airf/` to `~/.claude/skills/`. |
| **Codex, Cursor, and other coding agents** | Clone the repo. These tools read `AGENTS.md` at the root. The skill in `skills/md-airf/SKILL.md` uses the open Agent Skills format. |
| **GitHub Copilot** | Reads `.github/copilot-instructions.md`, which points to `AGENTS.md`. |
| **ChatGPT and other chat assistants** | Give it the `llms.txt` URL or the JSON URL below. Or upload the JSON file. |

Public URLs:

- Index for AI tools: https://raw.githubusercontent.com/dexcopeland/MD-AIRF/main/llms.txt
- Agent guide: https://raw.githubusercontent.com/dexcopeland/MD-AIRF/main/AGENTS.md
- Whole catalog in one file: https://raw.githubusercontent.com/dexcopeland/MD-AIRF/main/catalog/export/md-airf-catalog.json
- One control: https://raw.githubusercontent.com/dexcopeland/MD-AIRF/main/catalog/controls/AIRF-GOV-01.yaml

Tell the assistant that MD-AIRF is a DRAFT, and ask it to cite control IDs and the catalog version.

## License

The repo has an MIT License (`LICENSE`), added when the repo was created. It covers the MD-AIRF text and code. The framework IDs and short titles in `refs/` and in control mappings belong to their publishers, and their terms still apply. That includes CSA's AI Controls Matrix. CSA's AICM workbook is not included in this repo.

## Reassessment triggers

Any of these reopens a use case record. Only the affected controls are asked again.

- The model or model version changes.
- A new archetype is added, such as tools or MCP.
- The data level goes up.
- The tier goes up.
- A vendor turns on a new AI feature.
- For MCP servers: the tools, version, endpoint, terms, ownership, or advisories change.
- The yearly review date arrives for High-tier systems.

See `rules/applicability.md` for the full rules.

## Open items before 1.0.0

- Approve the 25 percent threshold for Low confidence in `rules/mcp-scoring.yaml`. It is still DRAFT.
- **Intentional deviation (Dex, 2026-12-02).** Level 3 or 4 data stays a Moderate floor, not High, which differs from the Responsible AI Policy v1.0. MD-AIRF will align when Dex's decoupled policy update is adopted.
- **On hold with that update.** AUP §200.2.12 requires approval for Level 2 or higher data, but the Moderate floor starts at Level 3. See `rules/applicability.md` section 8.
- **Resolved (Dex, 2026-12-02).** The Pending tier for Unknown answers follows the Implementation Guidance's "consult with DoIT" path. The use case stays blocked until DoIT resolves each Unknown.
- Neither Responsible AI document has numbered sections, so mappings cite headings.
- Re-score the 12 MCP audits dated 11-30-2026 with `rules/mcp-scoring.yaml`, and compare the results.
- **New in 0.3.0.** Confirm the source for "State critical government operations" in `rules/critical-infrastructure.yaml`. MD-AIRF found no published State list.
- **New in 0.3.0.** About 40 mappings cite the MCP Guidance Card v3.0 draft, which is not adopted. Re-check them when v3.0 is adopted or changed. Where v2.0 differs, the control notes say so.
- **New in 0.3.0.** Residual risk sign-off (AIRF-GOV-05) has no published State text. Confirm who signs.
- Review all 129 new controls. They are DRAFT.
- **New in 0.3.1.** When does the one hour start? MD-POL-209-01 §200.1.3 and MD-STD-308-IR-01 §308-6 (2026) say from discovery. The 2023 reporting requirements page says from confirmation. MD-AIRF follows the 2026 policy and standard. DoIT should update or retire the 2023 page.
- **New in 0.3.1.** The State policy suite has no AI-specific incident rule. MD-AIRF applies the general cybersecurity and privacy incident rules to AI incidents. Harmful outputs that are not security or privacy incidents, such as biased decisions, have no State reporting rule yet. AIRF-INC-01 and INC-03 send them to the SOC anyway, by Dex's decision.
- **New with the public repo.** Confirm that the MIT License fits State-authored text, or choose another license.
