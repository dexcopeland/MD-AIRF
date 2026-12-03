# Applicability rules (catalog 0.3.1)

These rules decide which controls an assessment asks about. The catalog is the single source of truth. Each assessment type is a profile that pulls the controls that apply.

## 1. Two inputs set what applies

1. **Impact tier.** This sets how deep the assessment goes. See section 2.
2. **AI archetypes.** These set which control families apply. A use case can have more than one archetype. It then gets every control that applies to any of its archetypes.

| Archetype key | Meaning |
|---|---|
| `vendor-embedded-ai-feature` | An AI feature inside a vendor product |
| `genai-assistant` | A generative AI assistant or chat tool |
| `rag-agency-data` | AI that searches and answers from agency data (retrieval-augmented generation, RAG) |
| `agent-tools-mcp` | An agent that takes actions with tools or Model Context Protocol (MCP) servers |
| `cloud-hosted-model` | A model on a cloud platform such as Amazon Bedrock, Google Vertex AI, or Azure AI Foundry |
| `agency-trained-model` | A model the agency trains or fine-tunes |
| `agency-built-mcp-server` | An MCP server the agency builds |

The catalog covers these **scope domains**: third-party risk for AI products, the development lifecycle for agency-built AI, MCP development, AI features turned on inside SaaS products the State already approved, and agents built on low-code platforms. Staff use of public chatbots is out of scope, because acceptable-use policy covers it.

## 2. Tier logic

Tiers run Low, Moderate, High, and Prohibited. A screen can also give the provisional result **"Pending - needs information."** `rules/tiering.yaml` holds the same rules in machine-readable form, and `schema/screen.schema.yaml` defines the screen record. The first rule that applies sets the tier, in this order:

1. **Prohibited.** The intake screen finds a prohibited condition.
   - The tool raises a **"Prohibited use detected"** flag and records the reason.
   - The assessor picks **Stop** or **Continue**:
     - **Stop:** the tool records the reason and sends the record to DoIT for review. No more control questions are asked.
     - **Continue:** the assessment goes on with the full **High** control set. This gives the reviewers more context when the record is escalated for human review of the policy and the use case.
   - While the flag is open, nobody can approve or deploy the use case. DoIT must clear the flag or confirm the prohibition.
   - **Prohibited conditions.** These come from the Responsible AI Policy v1.0 (05/23/25), under the heading "Prohibited Uses." `rules/tiering.yaml` quotes each one in full. Any one of them sets the flag:
     - real-time and covert biometric identification without the person's knowledge or meaningful consent;
     - emotion analysis;
     - fully automated decisions, such as agentic AI, that fall under "Unacceptable Risk";
     - social scoring;
     - cognitive behavioral manipulation of people or specific vulnerable groups.

     The policy's "Unacceptable Risk" tier also bans uses that violate fundamental rights, such as unlawful surveillance.
2. **Pending - needs information.** At least one high-risk screen answer is Unknown. See section 2.1.
3. **High.** This is the statutory test, and only the statutory test. A use case is High if it is **rights-impacting** under SF&P § 3.5-801(g) or **safety-impacting** under § 3.5-801(h). Section 3.5-801(d) counts both as high-risk. Critical infrastructure means the federal critical infrastructure sectors plus State critical government operations.
   - Control AIRF-IMP-01 records this decision.
   - Any Yes on the screen makes the use case High.
   - High always matches the High path in the AI Impact Assessment (AIA) tool.
4. **Moderate.** The use case is not High, and at least one **Moderate floor trigger** applies (approved by Dex, 2026-12-02):
   - The use case handles **Level 3 (Confidential) or Level 4 (Restricted)** data under the DoIT Data Classification Policy.
   - An **AI agent can write data or take actions** outside the AI app, such as send, delete, share, approve, or run code.
   - The agency **trains or fine-tunes** the model.
   - Members of the public use the **AI assistant directly**.

   **No floor trigger makes a use case High on its own.** Only the statutory test does. This keeps the floor triggers separate from the high-risk test.

   **Intentional deviation.** The Responsible AI Policy v1.0 says systems "will be considered high-risk if they meet the data classification criteria of Level 3 (Confidential) or 4 (Restricted) Data." MD-AIRF departs from that on purpose. On 2026-12-02, Dex decided that Level 3 or 4 data stays a Moderate floor. MD-AIRF will align when Dex's decoupled Responsible AI Policy update is adopted.
5. **Low.** Everything else.

### 2.1 The high-risk screen and Unknown answers

These rules were approved by Dex on 2026-12-02.

- **Every field is required.** The answers are Yes, No, or Unknown. The screen cannot finish with a blank field.
- **Unknown does not default to High.** Instead, any Unknown sets the provisional tier **"Pending - needs information."** This is how MD-AIRF follows the Implementation Guidance v1.0 (AI Intake Process, Step 1): "If you're still unsure about your use case's risk classification, consult with DoIT or default to the higher risk category." MD-AIRF takes the "consult with DoIT" path, which Dex decided on 2026-12-02. The use case stays pending until DoIT resolves each Unknown. While the tier is pending:
  - Nobody can approve or deploy the use case.
  - The full high-risk assessment does not start.
  - Every Unknown answer creates a follow-up item with a named owner and a due date. The owner works with DoIT to resolve it.
  - Baseline controls still run. Controls are chosen with a **baseline tier** of Moderate if any floor trigger applies, and Low if none does.
- **Re-run the screen once every Unknown has an answer.** The new answers set the real tier. If any answer is Yes, the use case becomes High and the full high-risk assessment starts. Close each follow-up item when its answer is in.
- **The validator checks the screen records.** `tools/validate.py` checks every record in `examples/screens/`, and fails if:
  - a required field has no answer;
  - an Unknown answer has no open follow-up item with an owner and a due date;
  - the recorded tier or baseline tier does not match these rules;
  - approval or deployment is not blocked while the tier is pending.

## 3. How a control is selected

A control applies to an assessment when all of these are true:

```
tier in control.applicability.tiers            (Prohibited + Continue uses High; Pending uses the baseline tier)
and (control.archetypes has "any" or shares an archetype with the use case)
and (control.scope_domains has "any" or shares a scope domain with the use case)
and (data_levels is missing, or includes the use case's highest data level)
and the assessment's profile is in control.profiles
and control.applicability.condition (if any) is met; the assessor marks a control "not applicable" with a reason
```

## 4. Profiles and depth

| Profile | What it asks |
|---|---|
| `srb-intake` | Only the screening controls (tier and archetypes). Target: 10 to 15 minutes. |
| `aia` | The full set for the tier. |
| `mcp-consume` | The MCP families (MPV, MTL, MAU, MEP, MDF, MTH, MSC, MHE), the agent controls, and anything still open in the use case record. This follows MCP Audit Bot's current method. |
| `mcp-build` | The MCP build families (MBT, MBS, MBK, MBR, MBA, MBL, MBD), plus the MCP families that also apply to builders. |
| `tprm` | The vendor-evidence controls (TPR, SAS, and the parts of IMP and DAT that a vendor can support). |

## 5. Assess once, reuse the answers

Each use case has one record that grows over time. Answers from SRB intake carry into the AIA, and an MCP audit reuses both. Each assessment asks only about controls that are still open. Each result records the catalog version it was scored against.

## 6. Evidence credit

- **Full credit** can close an item.
- **Partial credit** counts toward an item but cannot close it.
- Vendor attestations, and vendor documentation, earn **partial credit only. They never close an item** (decision of 2026-12-02, matching the AIA tool's current behavior and never-skip list). The schema enforces this.

## 7. Reassessment triggers

Any of these reopens the use case record. Only the affected controls are asked again.

- The model or model version changes.
- A new archetype is added, such as tools or MCP.
- The data level goes up.
- The tier goes up.
- A vendor turns on a new AI feature.
- For MCP servers: the tools, version, endpoint, terms, ownership, or advisories change (MCP Audit Bot method).
- The yearly review date arrives for High-tier systems. MCP servers are reviewed every 90 days under the bot's current method, and that interval is still an open question.

## 8. Open items from the policy check of 2026-12-02

These items are listed in `rules/tiering.yaml` under `open_items`. The tier rules above stay as they are until Dex decides each one.

| Item | Status |
|---|---|
| **AUP Level 2 approval.** MD-POL-203-01 §200.2.12 says AI may not be used with Level 2 or higher data unless the agency AO and Data Owner approve. The MD-AIRF Moderate floor starts at Level 3. | On hold until Dex's decoupled Responsible AI Policy update is adopted. The floor is unchanged. |
| **Policy data level and High.** The Responsible AI Policy v1.0 treats Level 3 or 4 data as high-risk. MD-AIRF sets High only by the § 3.5-801 test. | Intentional deviation, by Dex's decision of 2026-12-02. MD-AIRF will align when the decoupled update is adopted. |
| **State critical government operations (0.3.0).** AIRF-IMP-05 asks about these alongside the 16 CISA sectors. No published State list was found. | Open. Dex to confirm the source. See `rules/critical-infrastructure.yaml`. |
| **One-hour clock start (0.3.1).** MD-POL-209-01 §200.1.3 and MD-STD-308-IR-01 §308-6 (both 02/18/2026) start the one hour at discovery. The 2023 Cybersecurity Incident Reporting Requirements page starts it at confirmation. | Open. MD-AIRF follows the 2026 policy and standard. DoIT to update or retire the 2023 page. |
| **No AI-specific incident rule (0.3.1).** The State policy suite has no rule written for AI incidents. MD-AIRF applies the general cybersecurity and privacy incident rules, with the Maryland SOC as the point of contact (Dex, 2026-12-03). | Open. Harmful outputs that are not security or privacy incidents have no State rule yet. |
| **Default to the higher tier.** The Implementation Guidance says to "default to the higher risk category" when unsure. | Resolved by Dex on 2026-12-02. Pending follows the guidance's "consult with DoIT" path. |
