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

## Rev.5.3.3 assurance scope

**HG2 remeasurement requires byte-identical final GDS, extracted netlist and ordinary source files.** Even a timestamp change in these files breaks the match. Numeric tolerances apply only to the measurements specified at freeze.

### Checks performed on Rev.5.3.2

Fresh installation and upgrade were tested in isolated WSL environments. Sync preserved the contents of `governance/`, `verify/` and `workspace/`. Pi started offline with one-time approval. Persistent trust settings were unchanged, so only `project_trust` failed in standalone `doctor --strict`.

Template CI checks distribution settings. Measurements on a derived chip require a runner with the project's pinned EDA tools and PDK. The default runner stopped before measuring the synthetic DAC4. Six local controls passed, but fresh extractions from the same GDS produced different PEX files. The project has not entered formal HG2 review.

## Quick Start

> **External services.** Get permission before sending data externally. PRISM does not enforce spending, token or CPU time limits. Check provider limits and monitor usage.

1. On Linux, run `git clone --origin upstream https://github.com/eleva4890/prism-chip-template-public.git "$CHIP"` and `cd "$CHIP"`. Reserve `origin` for the dedicated chip repository. Obtain permission before sending chip data.
2. Check your authenticated Pi models (`pi --offline --list-models`), update `models` in `prism.json` (cross-vendor Reviewer required; do not assume placeholder names exist in your account), replace `ci_sha` with your pinned 40-char `PRISM_CI_SHA` from `eleva4890/prism-ic`, and run `prism sync --root .` to generate `.pi/pi-extensible-workflows/settings.json` (`modelAliases`), `workflows/*.js`, and a pinned `.github/workflows/prism-ci.yml`.
   - Complete the interview and save `intent.json` outside the chip. Skip only by explicit human choice. Before deliberation, have the Architect prepare steps 3–4 within the authorized scope. The reference feasibility example cannot establish feasibility for your chip.
   - Check installation with `prism doctor --strict --root .` and independent review isolation with `prism doctor --worker --root .`. A one-time Pi `--approve` applies only to that launch. It does not change standalone diagnostics or grant HG1/HG2 approval.
3. Customize `governance/` (DAG, physical budget & reserve, Must/Objective contracts, per-Work attempt limits, abort policy, optional `timeouts: {oracle_sec, evidence_sec}` for long EDA runs, and Bayesian `regret_policy`).
   - *`reserve` vs `reserve_policy` in `governance/budget.yaml`*: `reserve` is the integer headroom added to `sum(allocations)` during `A_budget_check` conservation (`allocations + reserve <= total`). `reserve_policy` controls Pre-HG1 Feasibility reserve thresholds (CLI/workflow `--min-reserve-permille` can only tighten `>= 150`). If a shuttle tile fixes part of the die, keep `reserve` consistent with `total - allocations` and declare a frozen `reserve_policy` (`min_reserve_permille`, optional `per_axis_min_reserve_permille`, optional named `fixed_committed: {<axis>: {amount: <int>, target: "<structure>"}}`, and mandatory `rationale`) inside `governance/budget.yaml`; `HG1_REVIEW.md` always displays unadjusted reserve alongside effective reserve and applied thresholds per axis.
4. Connect your target PDK / EDA toolchain (SKY130A, IHP SG13G2, GF180MCU, etc.) inside `verify/run_feasibility.py`, `verify/run_l1.py`, and `verify/run_work.py`. Starter `run_l1.py` and `run_work.py` **fail closed by default** (never trusting self-reported booleans in Builder-editable `design.json`) until wired to real EDA outputs.
   - *Read-only oracle scratch & `.spiceinit` (OSDI / PDK loading)*: PRISM mounts the entire oracle scratch directory read-only (`0o400`/`0o500`) with an empty `HOME=.oracle_home`. For PDKs requiring `.spiceinit` / OSDI loading (such as IHP SG13G2), create a writable temporary subdirectory inside `/tmp` from your oracle script and place `.spiceinit` / run `ngspice` there.
   - *Pre-design chips before HG1*: Commit frozen positive/negative fixture controls under `verify/fixtures/<WorkID>/{good,bad}/` (whole-Work) **or** per-check `verify/fixtures/<WorkID>/checks/<check_id>/{good,bad}/` (so analog Works can validate schematic checks and small DRC/LVS fixtures independently before layout exists), plus optionally `verify/fixtures/L1/{good,bad}/` for `run_l1.py`. Fixtures are cryptographically frozen but **never mounted** into the oracle scratch directory. Pre-HG1 verifies controls in parallel and records unimplemented Works (`unimplemented_works`); post-HG1 Atomic Gates strictly fail unimplemented Works.
   - Check requirement mappings with `prism hg1-precheck --root . --intent /abs/path/outside-chip/intent.json --json`. For one control pair, run `prism work-controls --root . --work W_analog --check drc --diagnostic --json` with your actual Work and check IDs. Neither diagnostic is formal evidence.
5. Commit `governance/` and `verify/`. Check `prism ralplan-evidence --root . --json` and address `blocked_reasons` before deliberation. Run Pi `workflows/pre-hg1.js` with `{"intent_path": "/abs/path/outside-chip/intent.json"}` or `{"skip_interview": true}`. Keep `ralplan.json` outside the chip. HG1 freeze requires passing mechanical checks, a complete RALPLAN review, `hg1_manifest.json` binding and human approval of the `prism hg1-dossier` via a `trustful` device key or `Strict` YubiKey WebAuthn signature.
   - *Live Dashboard*: Open the read-only monitor anytime via `/prism-dashboard` inside Pi or `prism dashboard --root .` standalone.
   - *Upgrading an unfrozen generic chip.* Preserve the original, follow the matching onboarding guide to update configuration and pins, then run `prism sync --root .`. Keep frozen projects on their original release. Leave fixed reference designs in `undine` mode.
6. After HG1 activation and signed verifier synchronization, set `PRISM_EPOCH_LEDGER` to the external attempt ledger bound in the contract. This example uses the personal ledger. Set `REPO_ID` to the numeric repository ID and `HG1_SHA` to the frozen commit. In an isolated Worker, keep `--repo-id` and also supply the signed attestation via `--freeze-attestation`. The `--trial-ledger` records separate search history.
   ```bash
   prism oracle-dag --root . --repo-id "$REPO_ID" --frozen "$HG1_SHA" --receipts-in ../receipts.json --receipts-out ../receipts.json --trial-ledger ../trials.jsonl --json
   ```
7. Generate the 3-layer HG2 Evidence Graph, Bayesian Regret Analysis, and cognitive TRR decision sheet (`prism hg2-dossier`) for final sovereign hardware sign-off.

## RALPLAN v2

`REVIEW_COMPLETE` in `prism.ralplan/v2` means independent deliberation ended. Once `ralplan-check` also passes, show the design authority every round in `HG1_REVIEW.md`, including interruptions, REVISE, REJECT and serious verifier objections. A v1 record requires a fresh review.

For chat approval, show all affected items and get explicit acceptance. If `owner_assumption_count` is positive, use `--accept-review-dissent <review_acceptance_sha256>` for the combined assumptions and objections. With no such assumptions and a positive `review_dissent_count`, use `--accept-review-dissent <review_dissent_sha256>`. Acceptance cannot waive failed checks or required HG2 verification.

## Preparing a new Epoch 1 design contract

When using the design-contract engine, complete `governance/plan.json` before a new HG1 freeze. Keep initial diagnosis and Interview available while preparing it. Map each required ID and corner to measurements, specify `mode` (`deterministic` or fixed-seed `mc`), include calibration inputs and record attempt limits. Keep keys and authenticated attempt records outside the chip. Before starting Work, the administrator must publish the signed generation to the protected `prism/verification/epoch-1` branch and synchronize local and CI copies. Pause merging through each change and recheck open Work PRs. Follow `docs/rev51-design-contract.md` and the synthetic `make_plan` example in `packages/prism-cli/tests/test_rev51_contract.py` in the matching engine. Keep existing freezes pinned.

## Chip preparation

Check Work and integration controls and `signoff_plot_plan` axes and conditions with `hg1-precheck`. Freeze required plots and obligations before signing. In `prism_review.json` hash the full obligation including its `contract:` ID. Example final artifacts are `final_gds.gds` and `extracted_netlist.spice`. See `docs/rev51-design-contract.md` in the pinned engine. Pin updates that change the target commit require fresh deliberation.

The administrator provisions the PDK and EDA declared in `governance/toolchain.json` on a disposable runner. Protect the calling workflow and set `PRISM_CI_SHA`, `PRISM_EDA_RUNNER` and `PRISM_CI_TIMEOUT_MINUTES`. Use `PRISM_FROZEN=false` only before freeze while the verification branch is absent. Remove the override at freeze and restrict updates to `prism/verification/epoch-1` to administrators.

After Interview, link each requirement ID to its checks in the design contract. Replace the unmeasured feasibility template with chip-specific evidence.

HG1 makes risks and verification responsibilities visible. Mechanical prerequisites must pass. Record dissent for the approver, including serious objections and unresolved assumptions requiring explicit acceptance. Do not wait for unanimity or an empty issue list.

LVS and PEX in `required_checks` need small controls before HG1, even for later obligations. Verify final GDS and extracted product performance at HG2.
