# PRISM Chip Template (v1 Generic Mixed-Signal)

English | [日本語](README.ja.md)

A chip-agnostic starter template for developing any Mixed-Signal IC under the [PRISM](https://github.com/eleva4890/prism-ic) governance engine without modifying PRISM core.

## Directory Layout

- `prism.json` — Cross-vendor model roles (`prism-architect`, `prism-builder`, `prism-reviewer`) and pinned PRISM CI reference.
- `governance/` — HG1-frozen contracts and plans (`dag.yaml`, `contract.json`, `budget.yaml` with `reserve` & `eco.allowed_pairs`, `floorplan.yaml`, `plan.json` with `regret_policy`).
- `verify/` — Chip-specific verification oracles (`run_feasibility.py`, `run_l1.py`, `run_work.py`, testbenches). Frozen at HG1 and executed read-only (`0o400`/`0o500`) by PRISM.
- `.agents/skills/prism-pre-hg1/SKILL.md` — Turnkey Pre-HG1 workflow skill (`prism-interview` → `prism-ralplan` with embedded Feasibility Study & Walking Skeleton → `[HG1]` PDR Exploration Authorization sheet).
- `workspace/cells/<WorkID>/` — Design Under Test (DUT); the **only** `write_scope` writable by Builder agents after HG1 Freeze.
- `.github/workflows/prism-ci.yml` — Reusable GitHub Actions caller invoking `eleva4890/prism-ic/.github/workflows/prism-chip-gate.yml` on every pull request.

## Quick Start

1. Create a new chip repository from this template.
2. Check your authenticated Pi models (`pi --offline --list-models`), update `models` in `prism.json` (cross-vendor Reviewer required; do not assume placeholder names exist in your account), replace `ci_sha` with your pinned 40-char `PRISM_CI_SHA` from `eleva4890/prism-ic`, and run `prism sync --root .` to generate `.pi/pi-extensible-workflows/settings.json` (`modelAliases`), `workflows/*.js`, and a pinned `.github/workflows/prism-ci.yml`.
3. Customize `governance/` (DAG, physical budget & reserve, Must/Objective contracts, `plan.json` compute budget, abort policy, optional `timeouts: {oracle_sec, evidence_sec}` for long EDA runs, and Bayesian `regret_policy`).
   - *`reserve` vs `reserve_policy` in `governance/budget.yaml`*: `reserve` is the integer headroom added to `sum(allocations)` during `A_budget_check` conservation (`allocations + reserve <= total`). `reserve_policy` controls Pre-HG1 Feasibility reserve thresholds (CLI/workflow `--min-reserve-permille` can only tighten `>= 150`). If a shuttle tile fixes part of the die, keep `reserve` consistent with `total - allocations` and declare a frozen `reserve_policy` (`min_reserve_permille`, optional `per_axis_min_reserve_permille`, optional named `fixed_committed: {<axis>: {amount: <int>, target: "<structure>"}}`, and mandatory `rationale`) inside `governance/budget.yaml`; `HG1_REVIEW.md` always displays unadjusted reserve alongside effective reserve and applied thresholds per axis.
4. Connect your target PDK / EDA toolchain (SKY130A, IHP SG13G2, GF180MCU, etc.) inside `verify/run_feasibility.py`, `verify/run_l1.py`, and `verify/run_work.py`. Starter `run_l1.py` and `run_work.py` **fail closed by default** (never trusting self-reported booleans in Builder-editable `design.json`) until wired to real EDA outputs.
   - *Read-only oracle scratch & `.spiceinit` (OSDI / PDK loading)*: PRISM mounts the entire oracle scratch directory read-only (`0o400`/`0o500`) with an empty `HOME=.oracle_home`. For PDKs requiring `.spiceinit` / OSDI loading (such as IHP SG13G2), create a writable temporary subdirectory inside `/tmp` from your oracle script and place `.spiceinit` / run `ngspice` there.
   - *Pre-design chips before HG1*: Commit frozen positive/negative fixture controls under `verify/fixtures/<WorkID>/{good,bad}/` (whole-Work) **or** per-check `verify/fixtures/<WorkID>/checks/<check_id>/{good,bad}/` (so analog Works can validate schematic checks and small DRC/LVS fixtures independently before layout exists), plus optionally `verify/fixtures/L1/{good,bad}/` for `run_l1.py`. Fixtures are cryptographically frozen but **never mounted** into the oracle scratch directory. Pre-HG1 verifies controls in parallel and records unimplemented Works (`unimplemented_works`); post-HG1 Atomic Gates strictly fail unimplemented Works.
5. Run the Pre-HG1 pipeline keeping intermediate artifacts (`intent.json`, `ralplan.json`) **outside** the chip repo (`prism-interview` is optional; `prism-ralplan` consensus + `hg1_manifest.json` binding are mandatory for HG1 Freeze): commit `governance/` & `verify/` → Pi `workflows/pre-hg1.js` (`{"intent_path": "/abs/path/outside-chip/intent.json"}` or `{"skip_interview": true}`) → `prism hg1-dossier`, then approve HG1 via `trustful` device key or `Strict` YubiKey WebAuthn signature.
   - *Live Dashboard*: Open the read-only monitor anytime via `/prism-dashboard` inside Pi or `prism dashboard --root .` standalone.
   - *Migrating from an older template*: set `"mode": "chip"` and a pinned 40-char `"ci_sha"` in `prism.json`, then run `prism sync --root .`.
6. Run parallel Work waves with Merkle Early Cutoff, external Trial Ledger tracking, and automatic Meso Level-1 slack transfer proposals:
   ```bash
   prism oracle-dag --root . --frozen <HG1_SHA> --receipts-in ../receipts.json --receipts-out ../receipts.json --trial-ledger ../trials.jsonl --json
   ```
7. Generate the 3-layer HG2 Evidence Graph, Bayesian Regret Analysis, and cognitive TRR decision sheet (`prism hg2-dossier`) for final sovereign hardware sign-off.
