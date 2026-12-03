# Copilot instructions

Read `AGENTS.md` at the repo root. It explains what MD-AIRF is, how the catalog is laid out, and the rules for agents.

Key rules:

- Answer from `catalog/controls/*.yaml`, and cite control IDs such as `AIRF-GOV-01`.
- Never invent a framework mapping ID. Use only IDs from `refs/verified-refs.yaml`.
- Write in Maryland plain language. Do not use IEEE references.
- MD-AIRF is a DRAFT (catalog 0.3.0). It is not adopted State policy.
- Run `python3 tools/validate.py --strict` and `python3 tools/build_export.py` after any change.
