# PRISM Chip Template (v1 Generic Mixed-Signal)

English | [日本語](README.ja.md)

A chip-agnostic starter template for developing any Mixed-Signal IC under the [PRISM](https://github.com/eleva4890/prism) governance engine without modifying PRISM core.

## Directory Layout

- `prism.json` — Cross-vendor model roles (`prism-architect`, `prism-builder`, `prism-reviewer`) and pinned PRISM CI SHA.
- `governance/` — Frozen contracts and plans (`dag.yaml`, `contract.json`, `budget.yaml`, `floorplan.yaml`, `plan.json`).
- `verify/` — Chip-specific verification oracles (`run_l1.py`, `run_work.py`, testbenches). Frozen at HG1 and executed read-only by PRISM.
- `workspace/cells/<WorkID>/` — Design Under Test (DUT); the **only** `write_scope` writable by Builder agents after HG1 Freeze.

## Quick Start

1. Create a new chip repository from this template.
2. Customize `governance/` (DAG, physical budget, Must/Objective contracts, `plan.json` compute budget & abort policy).
3. Connect your target PDK / EDA toolchain (SKY130A, IHP SG13G2, GF180MCU, etc.) inside `verify/run_l1.py` and `verify/run_work.py`.
4. Commit your Pre-HG1 baseline, run PRISM L1 Walking Skeleton & HG1 Dossier, and approve HG1 (`prism hg1-trustful` or `prism hg1-yubikey`).
5. Run Work exploration strictly within `workspace/cells/<WorkID>/` and sign off Tapeout via the 3-layer HG2 Dossier.
