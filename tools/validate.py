#!/usr/bin/env python3
"""Check every MD-AIRF control against the schema and the catalog rules.

Usage:  python3 tools/validate.py [--strict]
  --strict  treat plain-language warnings as errors.
Exit code 0 = no errors. Needs pyyaml and jsonschema (pip install -r tools/requirements.txt).
"""
import json
import re
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "schema" / "control.schema.yaml"
FAMILIES = ROOT / "catalog" / "families.yaml"
CATALOG = ROOT / "catalog" / "catalog.yaml"
REFS = ROOT / "refs" / "verified-refs.yaml"
CONTROLS = ROOT / "catalog" / "controls"
SCREEN_SCHEMA = ROOT / "schema" / "screen.schema.yaml"
TIERING = ROOT / "rules" / "tiering.yaml"
SCREENS = ROOT / "examples" / "screens"
PENDING = "Pending - needs information"

# Maryland Plain Language Standards: words to avoid (subset of the maryland-plain-language skill table).
BANNED = [
    "utilize", "leverage", "commence", "terminate", "prior to", "subsequent to", "in the event that",
    "in order to", "pursuant to", "in accordance with", "facilitate", "with regard to", "shall",
    "robust", "holistic", "ecosystem", "deep dive", "unlock", "going forward", "enterprise-grade",
    "rigorous", "indispensable", "landscape",
]
PASSIVE = re.compile(r"\b(is|are|was|were|be|been|being)\s+\w+ed\s+by\b", re.I)
MAX_WORDS_WARN, MAX_WORDS_ERR = 20, 28


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.?!])\s+", text.strip()) if s.strip()]


def plain_language(label, text, errors, warnings, max_sentences=None):
    low = text.lower()
    for w in BANNED:
        if re.search(r"\b" + re.escape(w) + r"\b", low):
            errors.append(f"{label}: avoid '{w}' (Maryland plain language)")
    sents = sentences(text)
    if max_sentences and len(sents) > max_sentences:
        errors.append(f"{label}: {len(sents)} sentences; keep to {max_sentences} or fewer")
    for s in sents:
        n = len(s.split())
        if n > MAX_WORDS_ERR:
            errors.append(f"{label}: sentence has {n} words (limit {MAX_WORDS_ERR}): '{s[:60]}...'")
        elif n > MAX_WORDS_WARN:
            warnings.append(f"{label}: sentence has {n} words (aim for {MAX_WORDS_WARN} or fewer): '{s[:60]}...'")
    if PASSIVE.search(text):
        warnings.append(f"{label}: possible passive voice: '{PASSIVE.search(text).group(0)}'")


def expected_tier(rec, fields):
    """Apply rules/tiering.yaml order: Prohibited, Pending, High, Moderate, Low. Returns (tier, baseline)."""
    answers = [rec["answers"].get(f, {}).get("answer") for f in fields]
    floor = any(rec.get("floor_triggers", {}).values())
    baseline = "Moderate" if floor else "Low"
    if rec.get("prohibited", {}).get("detected"):
        return "Prohibited", None
    if "Unknown" in answers:
        return PENDING, baseline
    if "Yes" in answers:
        return "High", None
    return baseline, None


def check_screens(controls_by_id, errors):
    """Check the tier rules, the mandatory screen fields, and the screen records in examples/screens/."""
    rules = yaml.safe_load(TIERING.read_text())
    screen = rules["high_risk_screen"]
    fields = screen["fields"]
    trigger_ids = {t["id"] for t in rules["moderate_floor_triggers"]}
    if screen["unknown"]["defaults_to_high"] is not False:
        errors.append("tiering.yaml: Unknown must not default to High")
    ctl = controls_by_id.get(screen["control"])
    questions = {q["id"]: q for q in (ctl or {}).get("questions", [])}
    for f in fields:
        q = questions.get(f)
        if not q:
            errors.append(f"tiering.yaml: screen field {f} is not a question in {screen['control']}")
        elif q.get("answer_type") != "yes-no-unknown" or q.get("mandatory") is not True:
            errors.append(f"{f}: high-risk screen fields must be mandatory with answer_type yes-no-unknown")
    schema = yaml.safe_load(SCREEN_SCHEMA.read_text())
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    paths = sorted(SCREENS.glob("*.yaml"))
    for path in paths:
        rec = json.loads(json.dumps(yaml.safe_load(path.read_text()), default=str))  # YAML dates -> strings
        label = f"screen {path.name}"
        bad = sorted(validator.iter_errors(rec), key=lambda e: list(e.path))
        for err in bad:
            loc = "/".join(str(p) for p in err.path) or "(root)"
            errors.append(f"{label}: schema: {loc}: {err.message}")
        if bad:
            continue
        for f in fields:
            if f not in rec["answers"]:
                errors.append(f"{label}: mandatory field {f} has no answer")
        if set(rec["floor_triggers"]) != trigger_ids:
            errors.append(f"{label}: floor_triggers must list exactly {sorted(trigger_ids)}")
        open_fu = {fu["field"] for fu in rec["follow_ups"] if fu["status"] == "open"}
        for f, a in rec["answers"].items():
            if a["answer"] == "Unknown" and f not in open_fu:
                errors.append(f"{label}: {f} is Unknown but has no open follow-up item with an owner and due date")
            if a["answer"] != "Unknown" and f in open_fu:
                errors.append(f"{label}: {f} is answered but its follow-up is still open; mark it answered and re-run the screen")
        tier, baseline = expected_tier(rec, fields)
        res = rec["result"]
        if res["tier"] != tier:
            errors.append(f"{label}: tier is {res['tier']!r} but the rules give {tier!r}")
        if tier == PENDING and res.get("baseline_tier") != baseline:
            errors.append(f"{label}: baseline_tier must be {baseline} while pending")
        if tier in (PENDING, "Prohibited") and not (res["approval_blocked"] and res["deployment_blocked"]):
            errors.append(f"{label}: approval and deployment must be blocked while the tier is {tier}")
    return len(paths)


SRB_MAX_QUESTIONS = 20      # about 10 to 15 minutes at 30 to 45 seconds a question
CRIT_INFRA = ROOT / "rules" / "critical-infrastructure.yaml"


def check_profiles(controls, errors):
    """Keep the srb-intake screen short, and keep the critical infrastructure list in step with AIRF-IMP-05."""
    n = 0
    for c in controls:
        if "srb-intake" in c["profiles"]:
            n += sum(1 for q in c["questions"] if "srb-intake" in q.get("profiles", c["profiles"]))
    if n > SRB_MAX_QUESTIONS:
        errors.append(f"srb-intake has {n} questions; keep it to {SRB_MAX_QUESTIONS} or fewer (about 15 minutes)")
    ci = yaml.safe_load(CRIT_INFRA.read_text())
    want = ci["cisa_sectors"]["sectors"] + [o["name"] for o in ci["state_operations"]] + ["None"]
    if len(ci["cisa_sectors"]["sectors"]) != 16:
        errors.append("critical-infrastructure.yaml: expected the 16 CISA sectors")
    imp = next((c for c in controls if c["id"] == "AIRF-IMP-05"), None)
    got = (imp or {}).get("questions", [{}])[0].get("options")
    if got != want:
        errors.append("AIRF-IMP-05.q1 options must match rules/critical-infrastructure.yaml plus 'None'")
    return n


def main(strict=False):
    errors, warnings = [], []
    schema = yaml.safe_load(SCHEMA.read_text())
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)

    fams = yaml.safe_load(FAMILIES.read_text())["families"]
    fam_by_prefix = {}
    for f in fams:
        for key in ("prefix", "name", "purpose", "ai_rmf", "profiles"):
            if key not in f:
                errors.append(f"families.yaml: family {f.get('prefix')} missing '{key}'")
        if f["prefix"] in fam_by_prefix:
            errors.append(f"families.yaml: duplicate prefix {f['prefix']}")
        fam_by_prefix[f["prefix"]] = f
        bad = set(f.get("ai_rmf", [])) - {"Govern", "Map", "Measure", "Manage"}
        if bad:
            errors.append(f"families.yaml: {f['prefix']} has unknown AI RMF functions {sorted(bad)}")
        plain_language(f"families.yaml {f['prefix']} purpose", f.get("purpose", ""), errors, warnings)

    catalog_version = yaml.safe_load(CATALOG.read_text())["version"]
    refs = yaml.safe_load(REFS.read_text())["frameworks"]
    framework_enum = set(schema["$defs"]["framework"]["enum"])
    for fw in framework_enum - set(refs):
        errors.append(f"verified-refs.yaml: no entry for framework {fw}")

    files = sorted(CONTROLS.glob("*.yaml"))
    if not files:
        errors.append("no controls found in catalog/controls/")
    seen = set()
    controls_by_id = {}
    todo_count = 0
    for path in files:
        try:
            c = yaml.safe_load(path.read_text())
        except yaml.YAMLError as exc:
            errors.append(f"{path.name}: YAML error: {exc}")
            continue
        label = c.get("id", path.stem) if isinstance(c, dict) else path.stem
        for err in sorted(validator.iter_errors(c), key=lambda e: list(e.path)):
            loc = "/".join(str(p) for p in err.path) or "(root)"
            errors.append(f"{label}: schema: {loc}: {err.message}")
        if not isinstance(c, dict) or "id" not in c:
            continue
        cid = c["id"]
        if path.stem != cid:
            errors.append(f"{path.name}: file name must match id {cid}")
        if cid in seen:
            errors.append(f"{cid}: duplicate id")
        seen.add(cid)
        controls_by_id[cid] = c
        prefix = cid.split("-")[1]
        if c.get("family") != prefix:
            errors.append(f"{cid}: family '{c.get('family')}' does not match id prefix '{prefix}'")
        fam = fam_by_prefix.get(prefix)
        if not fam:
            errors.append(f"{cid}: family {prefix} is not in catalog/families.yaml")
        else:
            extra = set(c.get("profiles", [])) - set(fam["profiles"])
            if extra:
                warnings.append(f"{cid}: profiles {sorted(extra)} are not listed for family {prefix}")
        if c.get("catalog_version_added", "0.0.0") > catalog_version:
            errors.append(f"{cid}: catalog_version_added is newer than catalog version {catalog_version}")
        for o in c.get("assessment_objectives", []):
            if not o["id"].startswith(cid + "."):
                errors.append(f"{cid}: objective id {o['id']} must start with {cid}.")
        for q in c.get("questions", []):
            if not q["id"].startswith(cid + "."):
                errors.append(f"{cid}: question id {q['id']} must start with {cid}.")
            plain_language(f"{cid} {q['id']}", q["text"], errors, warnings, max_sentences=1)
        plain_language(f"{cid} statement", c.get("statement", ""), errors, warnings, max_sentences=3)
        plain_language(f"{cid} title", c.get("title", ""), errors, warnings, max_sentences=1)
        app = c.get("applicability", {})
        for key in ("archetypes", "scope_domains"):
            vals = app.get(key, [])
            if "any" in vals and len(vals) > 1:
                errors.append(f"{cid}: applicability.{key} uses 'any' with other values")
        if c.get("severity", {}).get("mcp_scoring", {}).get("in_scope") is True:
            if not ({"mcp-consume", "mcp-build"} & set(c.get("profiles", []))):
                errors.append(f"{cid}: mcp_scoring.in_scope is true but the control has no MCP profile")
        ov = c.get("severity", {}).get("mcp_scoring", {})
        if "weight_override" in ov and not ov.get("override_reason"):
            errors.append(f"{cid}: weight_override needs override_reason")
        for m in c.get("mappings", []):
            fw, ref = m.get("framework"), str(m.get("ref", ""))
            if ref.startswith("TODO"):
                todo_count += 1
                if m.get("verified"):
                    errors.append(f"{cid}: {fw} ref is TODO but verified is true")
                continue
            entry = refs.get(fw)
            if not entry:
                errors.append(f"{cid}: framework {fw} has no entry in verified-refs.yaml")
                continue
            if not re.match(entry["ref_pattern"], ref):
                errors.append(f"{cid}: {fw} ref '{ref}' does not match the expected format {entry['ref_pattern']}")
            if m.get("verified") and ref not in entry["ids"]:
                errors.append(f"{cid}: {fw} ref '{ref}' is marked verified but is not in refs/verified-refs.yaml")
        if "IEEE" in yaml.safe_dump(c):
            errors.append(f"{cid}: IEEE is out of scope for MD-AIRF")

    n_screens = check_screens(controls_by_id, errors)
    n_srb = check_profiles(list(controls_by_id.values()), errors)

    if strict:
        errors += [f"(strict) {w}" for w in warnings]
        warnings = []
    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")
    print(f"\nChecked {len(files)} controls, {len(fams)} families, and {n_screens} screen records against catalog {catalog_version}. "
          f"{len(errors)} errors, {len(warnings)} warnings, {todo_count} TODO mappings. "
          f"srb-intake: {n_srb} questions (limit {SRB_MAX_QUESTIONS}).")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(strict="--strict" in sys.argv))
