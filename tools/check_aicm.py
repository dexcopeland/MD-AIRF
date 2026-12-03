#!/usr/bin/env python3
"""Check every CSA-AICM ref in refs/verified-refs.yaml and catalog/controls/*.yaml against CSA's official AICM workbook.

Usage:  python3 tools/check_aicm.py /path/to/AICM-official.xlsx
Checks: the workbook version matches the framework key; every control ID exists and its title matches the one
recorded in verified-refs.yaml; every AI-CAIQ question ID exists under the right control. Needs openpyxl.
Exit code 0 = all refs found and matching.
"""
import glob
import re
import sys
from pathlib import Path

import openpyxl
import yaml

ROOT = Path(__file__).resolve().parent.parent
CTL_ID = re.compile(r"^[A-Z&]+-\d\d$")
Q_ID = re.compile(r"^[A-Z&]+-\d\d\.\d+$")


def main(xlsx):
    wb = openpyxl.load_workbook(xlsx, data_only=True)  # read_only mode drops AI-CAIQ cells
    meta = next(wb["AICM"].iter_rows(max_row=1, values_only=True))[0]
    version = re.search(r'"specification_version":"([0-9.]+)"', meta).group(1)
    controls, questions, cur = {}, {}, None
    for r in wb["AICM"].iter_rows(values_only=True):
        if r[2] and CTL_ID.match(str(r[2]).strip()):
            controls[str(r[2]).strip()] = str(r[1]).strip()
    for r in wb["AI-CAIQ"].iter_rows(values_only=True):
        if len(r) > 4 and r[2] and CTL_ID.match(str(r[2]).strip()):
            cur = str(r[2]).strip()
        if len(r) > 4 and r[4] and Q_ID.match(str(r[4]).strip()):
            questions[str(r[4]).strip()] = cur
    key = f"CSA-AICM-{version}"
    refs = yaml.safe_load((ROOT / "refs" / "verified-refs.yaml").read_text())["frameworks"]
    errors = []
    if key not in refs:
        errors.append(f"workbook is {version}, but verified-refs.yaml has no {key} entry")
    ids = refs.get(key, {}).get("ids", {})
    for ref, title in ids.items():
        if Q_ID.match(ref):
            if questions.get(ref) != ref.split(".")[0]:
                errors.append(f"AI-CAIQ question {ref} not found under {ref.split('.')[0]}")
        elif ref not in controls:
            errors.append(f"control {ref} not in workbook")
        elif controls[ref] != str(title).strip():
            errors.append(f"{ref}: title {title!r} != workbook {controls[ref]!r}")
    used = 0
    for f in sorted(glob.glob(str(ROOT / "catalog" / "controls" / "*.yaml"))):
        c = yaml.safe_load(Path(f).read_text())
        for m in c["mappings"]:
            if m["framework"].startswith("CSA-AICM"):
                used += 1
                if m["framework"] != key:
                    errors.append(f"{c['id']}: framework {m['framework']} != workbook {key}")
                if m["ref"] not in controls and m["ref"] not in questions:
                    errors.append(f"{c['id']}: {m['ref']} not in workbook")
    for e in errors:
        print(f"ERROR {e}")
    print(f"Workbook AICM {version}: {len(controls)} controls, {len(questions)} AI-CAIQ questions. "
          f"Checked {len(ids)} verified refs and {used} control mappings. {len(errors)} errors.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
