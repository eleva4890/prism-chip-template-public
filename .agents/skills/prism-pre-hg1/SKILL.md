---
name: prism-pre-hg1
description: Run PRISM Pre-HG1 Mixed-Signal IC specification interview (`prism-interview`), adversarial consensus planning with embedded Feasibility Study and Walking Skeleton (`prism-ralplan`), and PDR Exploration Authorization Dossier generation (`prism hg1-dossier`).
---

# PRISM Pre-HG1 Workflow (`prism-interview` → `prism-ralplan` → `[HG1] PDR Sign-off`)

At **HG1 (Architecture & Spec Freeze Review)**, the human Design Authority answers one sovereign question:

> **May we cryptographically freeze this Target Spec, Verification Testbench Plan, and Budget Envelope, and grant AI agents authority to run autonomous implementation and 3-loop optimization?**

Never jump straight into circuit coding or request HG1 sign-off on prose alone. Execute the two Pre-HG1 stages below in order, storing intermediate JSON records outside the chip repository (e.g., `../.prism-pre-hg1/`).

---

## Stage 1: `prism-interview` (6-Dimension Specification Disambiguation)

1. Extract all already-specified facts from the user's specification into an external `intent_spec.json` (`prism.intent-spec/v1`) covering the 6 Mixed-Signal IC dimensions:
   - `process_shuttle_boundary` (weight `20%`): Target PDK, shuttle/tile dimensions, pad/MUX limits.
   - `power_clock_interface` (weight `15%`): Supply domains, voltage tolerances, clocks, Kelvin/digital pins.
   - `hard_must_vs_target_specs` (weight `25%`): Hard Spec disqualification limits vs optimization targets.
   - `pvt_mc_verification_scope` (weight `15%`): PVT corners, Monte Carlo sample size, Post-PEX scope.
   - `tradeoff_hierarchy` (weight `15%`): Non-negotiables vs acceptable compromises, What is frozen vs How is delegated.
   - `resource_abort_policy` (weight `10%`): Max LLM USD & CPU-hour spend cap and automatic stop rules.
2. Run the deterministic ambiguity gate:
   ```bash
   prism interview-check --intent ../.prism-pre-hg1/intent_spec.json --json
   ```
3. **Zero-Friction Rule**:
   - If `ready_for_ralplan == true` (weighted ambiguity `<= 15%` and every dimension `>= 70%`), ask **zero** redundant questions and proceed immediately to Stage 2.
   - If `ready_for_ralplan == false`, ask **only** the single highest-weight `next_question` returned by `prism interview-check`, update `intent_spec.json`, and re-run until `ready_for_ralplan == true`.

---

## Stage 2: `prism-ralplan` (Consensus Loop with Embedded Feasibility & Walking Skeleton)

Inside `prism-ralplan` (`1..5` iterations), `Feasibility Study` and `Walking Skeleton` are executed **inside every iteration** before spending Cross-Vendor Critic tokens:

1. **Planner Blueprint**:
   - Compare **$\ge 2$ viable architectures / DAG topologies** (including Meso Level-1 slack pairs and Merkle Early Cutoff boundaries).
   - Define `governance/{dag.yaml, contract.json, budget.yaml, floorplan.yaml, plan.json}`, `verify/{run_feasibility.py, run_l1.py, run_work.py}`, `planned_coverage`, and mandatory HG2 `plot_plan`.
   - Write **$\ge 3$ Pre-Mortem scenarios** ($\ge 1$ `physics_cliff` + $\ge 2$ `reward_hacking` loopholes). **Prose-only mitigations are forbidden**: every Pre-Mortem item must bind `mitigation_ref` to an executable `work_check`, `work_corner`, `plot_plan`, `dut_equivalence`, or `write_scope_lock`.
   - If re-entering after `ECO_ROLLBACK_TO_HG1` (`epoch > 1`), pass `--prior-guards <macro_compiled_guards.json>` and bind every prior-Epoch `promoted_assertions` ID into `pre_mortem[].promoted_from_guard_id`.
   - Statically compile the execution graph (`prism compile-graph --root . --json`) to verify pairwise `write_scope` disjointness, multi-hop transitive `overlay_write_scope`, `Stale` blast radius, and the Critical-Path Work chain before launching trials.
   - When delegating `intent_spec`, `planner_blueprint`, `challenger_review`, or `critic_review` to subagents (`--output-schema` / `submit_result`), export the exact schema via `prism schema --name <schema_id> --root .` and validate every response via `prism schema --validate <schema_id> --root . --input <payload.json> --json` (repairing only schema/reference errors, never softening a `REJECT` / `BLOCK` verdict).
2. **Deterministic Evidence Pass (`Feasibility Study` + `Walking Skeleton` + `Write-Scope Tamper Lock`)**:
   Commit the Pre-HG1 candidate on your working branch and run:
   ```bash
   prism ralplan-evidence --root . --output ../.prism-pre-hg1/ralplan_evidence.json --json
   ```
   - If `status == "ESCALATED_INFEASIBLE"`, **stop** and present the measured `counterexample` and `recommended_relaxations` to the user to renegotiate Stage 1 specs (e.g., `1x1 -> 1x2` tile).
   - Verify physical budget reserve is **`>= 15%`** on every axis, L1 and Work DAG dry-run pass, and the 1-byte `verify/` tamper probe is rejected.
3. **Challenger & Cross-Vendor Critic Review**:
   - Run the **Challenger** pass (steelman argument for the best ruled-out architecture + Work convergence check).
   - Run the **Cross-Vendor Critic** pass using a model from a **different vendor** than Architect and Builder (`prism.json`), auditing exclusively for testbench reward-hacking loopholes, missing PVT/PEX cliffs, and unbound assumptions.
   - Record the iteration in `../.prism-pre-hg1/ralplan.json` (`prism.ralplan/v1`). If Critic votes `REJECT`, fix `governance/` or `verify/`, commit, and run the next iteration (`max 5`).
4. **Mechanical Gate Verification**:
   ```bash
   prism ralplan-check --root . --intent ../.prism-pre-hg1/intent_spec.json --ralplan ../.prism-pre-hg1/ralplan.json --json
   ```

---

## Stage 3: Compile `[HG1]` PDR Exploration Authorization Sheet & Await Human Sign-off

1. Compile the SSOT-verified HG1 PDR bundle (`hg1_manifest.json`, `evidence_graph.json`, `HG1_REVIEW.md`, `hg1_review.html`, and inline SVGs):
   ```bash
   prism hg1-dossier --root . --intent ../.prism-pre-hg1/intent_spec.json --ralplan ../.prism-pre-hg1/ralplan.json --output ../.prism-pre-hg1/hg1_dossier --json
   ```
   (`prism hg1-dossier` exits `1` fail-closed if `freeze_allowed` is `false`.)
2. Present `hg1_review.html` / `HG1_REVIEW.md` to the human Design Authority and wait for sovereign HG1 Freeze approval (`Strict` YubiKey WebAuthn or `trustful` device key) before launching Post-HG1 Builder exploration.
