# PRISM Chip Repository Agent Guide

This repository follows the **PRISM v1 Chip Template** structure. Put chip-specific circuit/PDK notes in `AGENTS.local.md`.

## Strict Phase Boundaries

1. **Before HG1 Freeze (Pre-HG1)**:
   - Humans and the Architect may edit `prism.json`, `governance/{dag.yaml, contract.json, budget.yaml, floorplan.yaml, plan.json}`, and `verify/{run_l1.py, run_work.py, ...}`.
   - Run `verify/run_l1.py` (`prism.l1-measurement/v1`) and verify `blockers: []` before requesting HG1 sign-off.
2. **After HG1 Freeze (Work Exploration — Micro & Meso Loops)**:
   - `governance/` and `verify/` are **cryptographically frozen**. Any 1-byte modification outside a Work's declared `write_scope` (`workspace/cells/<WorkID>/...`) is rejected fail-closed by PRISM's `oracle_runner`.
   - Builders must edit **only** their assigned `workspace/cells/<WorkID>/` files.
   - If a contract, budget cap, or testbench must change, **stop** and propose an ECO back to HG1 (`ECO_ROLLBACK_TO_HG1`) rather than editing frozen files.
3. **HG2 Sign-Off (3-Layer Tapeout Gate)**:
   - Layer 0 (CI `CanTapeout`) Hard Failures can never be waived.
   - Layer 1 (Cross-Vendor Reviewer) has Veto (`BLOCK`) / `ESCALATE_WITH_WAIVERS` / `PASS_TO_HUMAN` authority only — never Approve authority.
   - Layer 2 (Human) records final decisions (`APPROVE_TAPEOUT`, `SCRAP_AND_REBUILD`, `ECO_ROLLBACK_TO_HG1`, `REJECT_TO_ITERATE`, `ABORT_PROJECT`) exclusively in the external hardware-signed ledger — never by editing repo files.
