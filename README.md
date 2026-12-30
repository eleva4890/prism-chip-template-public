# PRISM Chip Template (v1 Generic Mixed-Signal)

English | [日本語](README.ja.md)

A chip-agnostic starter template for developing any Mixed-Signal IC under the [PRISM](https://github.com/eleva4890/prism-ic) governance engine without modifying PRISM core.

## Directory Layout

- `prism.json` — Cross-vendor model roles (`prism-architect`, `prism-builder`, `prism-reviewer`) and pinned PRISM CI reference.
- `governance/` — HG1-frozen contracts and plans (`dag.yaml`, `contract.json`, `budget.yaml` with `reserve` & `eco.allowed_pairs`, `floorplan.yaml`, `plan.json` with `regret_policy`).
- `verify/` — Chip-specific verification oracles (`run_feasibility.py`, `run_l1.py`, `run_work.py`, testbenches). Frozen at HG1 and executed read-only (`0o400`/`0o500`) by PRISM.
- `.agents/skills/prism-pre-hg1/SKILL.md` — Turnkey Pre-HG1 workflow skill (`prism-interview` → `prism-ralplan` with embedded Feasibility Study & Walking Skeleton → `[HG1]` PDR Exploration Authorization sheet).
- `workspace/cells/<WorkID>/` — Design Under Test (DUT); the **only** `write_scope` writable by Builder agents after HG1 Freeze.
- `.github/workflows/prism-ci.yml` — Calls the pinned PRISM workflow on every pull request. Only the official [distribution repository](https://github.com/eleva4890/prism-chip-template-public) runs **Template integrity**. It checks generated files and rejects changes to `governance/`, `verify/` or `workspace/`. It issues no chip verdict. Derived repositories run the Pre-HG1 L1 or Post-HG1 Work DAG checks, including when the PDK or EDA setup is incomplete.

## Quick Start

> **Compute usage and costs** — Even with a PRISM budget, repeated AI design iterations and verification runs can waste computing resources and incur unexpected API charges, so check each provider’s limits and monitor usage.

1. Create a new chip repository from this template.
2. Check your authenticated Pi models (`pi --offline --list-models`), update `models` in `prism.json` (cross-vendor Reviewer required; do not assume placeholder names exist in your account), replace `ci_sha` with your pinned 40-char `PRISM_CI_SHA` from `eleva4890/prism-ic`, and run `prism sync --root .` to generate `.pi/pi-extensible-workflows/settings.json` (`modelAliases`), `workflows/*.js`, and a pinned `.github/workflows/prism-ci.yml`.
   - Complete the interview and save `intent.json` outside the chip. Skip only by explicit human choice. Before deliberation, have the Architect prepare steps 3–4 within the authorized scope. The reference feasibility example cannot establish feasibility for your chip.
3. Customize `governance/` (DAG, physical budget & reserve, Must/Objective contracts, `plan.json` compute budget, abort policy, optional `timeouts: {oracle_sec, evidence_sec}` for long EDA runs, and Bayesian `regret_policy`).
   - *`reserve` vs `reserve_policy` in `governance/budget.yaml`*: `reserve` is the integer headroom added to `sum(allocations)` during `A_budget_check` conservation (`allocations + reserve <= total`). `reserve_policy` controls Pre-HG1 Feasibility reserve thresholds (CLI/workflow `--min-reserve-permille` can only tighten `>= 150`). If a shuttle tile fixes part of the die, keep `reserve` consistent with `total - allocations` and declare a frozen `reserve_policy` (`min_reserve_permille`, optional `per_axis_min_reserve_permille`, optional named `fixed_committed: {<axis>: {amount: <int>, target: "<structure>"}}`, and mandatory `rationale`) inside `governance/budget.yaml`; `HG1_REVIEW.md` always displays unadjusted reserve alongside effective reserve and applied thresholds per axis.
4. Connect your target PDK / EDA toolchain (SKY130A, IHP SG13G2, GF180MCU, etc.) inside `verify/run_feasibility.py`, `verify/run_l1.py`, and `verify/run_work.py`. Starter `run_l1.py` and `run_work.py` **fail closed by default** (never trusting self-reported booleans in Builder-editable `design.json`) until wired to real EDA outputs.
   - *Read-only oracle scratch & `.spiceinit` (OSDI / PDK loading)*: PRISM mounts the entire oracle scratch directory read-only (`0o400`/`0o500`) with an empty `HOME=.oracle_home`. For PDKs requiring `.spiceinit` / OSDI loading (such as IHP SG13G2), create a writable temporary subdirectory inside `/tmp` from your oracle script and place `.spiceinit` / run `ngspice` there.
   - *Pre-design chips before HG1*: Commit frozen positive/negative fixture controls under `verify/fixtures/<WorkID>/{good,bad}/` (whole-Work) **or** per-check `verify/fixtures/<WorkID>/checks/<check_id>/{good,bad}/` (so analog Works can validate schematic checks and small DRC/LVS fixtures independently before layout exists), plus optionally `verify/fixtures/L1/{good,bad}/` for `run_l1.py`. Fixtures are cryptographically frozen but **never mounted** into the oracle scratch directory. Pre-HG1 verifies controls in parallel and records unimplemented Works (`unimplemented_works`); post-HG1 Atomic Gates strictly fail unimplemented Works.
5. Commit `governance/` and `verify/`. Check `prism ralplan-evidence --root . --json` and address `blocked_reasons` before deliberation. Run Pi `workflows/pre-hg1.js` with `{"intent_path": "/abs/path/outside-chip/intent.json"}` or `{"skip_interview": true}`. Keep `ralplan.json` outside the chip. HG1 freeze requires a complete RALPLAN review, `hg1_manifest.json` binding and human approval of the `prism hg1-dossier` via a `trustful` device key or `Strict` YubiKey WebAuthn signature.
   - *Live Dashboard*: Open the read-only monitor anytime via `/prism-dashboard` inside Pi or `prism dashboard --root .` standalone.
   - *Migrating from an older template*: set `"mode": "chip"` and a pinned 40-char `"ci_sha"` in `prism.json`, then run `prism sync --root .`.
6. Run parallel Work waves with Merkle Early Cutoff, external Trial Ledger tracking, and automatic Meso Level-1 slack transfer proposals:
   ```bash
   prism oracle-dag --root . --frozen <HG1_SHA> --receipts-in ../receipts.json --receipts-out ../receipts.json --trial-ledger ../trials.jsonl --json
   ```
7. Generate the 3-layer HG2 Evidence Graph, Bayesian Regret Analysis, and cognitive TRR decision sheet (`prism hg2-dossier`) for final sovereign hardware sign-off.

## RALPLAN v2

`prism.ralplan/v2` records completed audits. `REVIEW_COMPLETE` allows human review only when `ralplan-check` also passes. REVISE, REJECT and serious Oracle findings remain visible to the owner. Read every round in `HG1_REVIEW.md`, including interrupted reviews and unresolved objections. For chat approval with a nonzero `review_dissent_count`, obtain explicit human acceptance of the entire list and supply `--accept-review-dissent <review_dissent_sha256>` with the confirmed subject. Never infer acceptance. A human decision cannot waive a failed check or a required HG2 test. Re-run deliberation to migrate a v1 record.

## Preparing a new Epoch 1 design contract

When using the design-contract engine, complete `governance/plan.json` before a new HG1 freeze. Keep initial diagnosis and Interview available while preparing it. Map each required ID and corner to measurements, specify `mode` (`deterministic` or fixed-seed `mc`), include calibration inputs and record attempt limits. Keep keys and accounting outside the chip. Before starting Work, the administrator must publish the signed generation to the protected `prism/verification/epoch-1` branch and synchronize local and CI copies. Pause merging through each change and recheck open Work PRs. Follow `docs/rev51-design-contract.ja.md` and the synthetic `make_plan` example in `packages/prism-cli/tests/test_rev51_contract.py` in the matching engine. Keep existing freezes pinned.

## Chip preparation

The administrator provisions the PDK and EDA declared in `governance/toolchain.json` on a disposable runner. Protect the calling workflow and set `PRISM_CI_SHA`, `PRISM_EDA_RUNNER` and `PRISM_CI_TIMEOUT_MINUTES`. Use `PRISM_FROZEN=false` only before freeze while the verification branch is absent. Remove the override at freeze and restrict updates to `prism/verification/epoch-1` to administrators.

After Interview, link each requirement ID to its checks in the design contract. Replace the unmeasured feasibility template with chip-specific evidence.

HG1 makes risks and verification responsibilities visible. Mechanical prerequisites must pass. Record dissent for the approver, including serious objections and unresolved assumptions requiring explicit acceptance. Do not wait for unanimity or an empty issue list.

LVS and PEX in required_checks need small controls before HG1, even for later obligations. Verify final GDS and extracted product performance at HG2.
