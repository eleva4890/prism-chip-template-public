# Verification Oracles (`verify/`)

PRISM executes scripts in this directory inside an isolated, read-only `/tmp` scratch directory from the HG1-frozen Git commit.

## Rules & Execution Environment

- **Non-executable Git mode (`100644`)**: Commit all files under `verify/` without the executable bit (`git update-index --chmod=-x <file> && chmod -x <file>`). PRISM invokes `verify/*.py` via `python3` directly and `verify/*.sh` via `/bin/bash`.
- **Clean toolchain `PATH`**: When `governance/toolchain.json` is present, PRISM resolves custom/user tool directories (e.g. `/opt/prism-tools/...`, `~/.local/bin`, venv) ahead of `/usr/local/bin`, `/usr/bin`, and `/bin`, and exports `PRISM_PDK_ROOT`, `PRISM_PDK_ID`, `PRISM_PDK_REVISION`, `PRISM_MAGIC_PRELUDE` (when configured), and `PYTHONPATH`/`LD_LIBRARY_PATH`.
- **External artifact archiving (`PRISM_ARTIFACTS_DIR`)**: When `prism oracle-work` or `prism oracle-dag` is invoked with `--artifacts-out <external_dir>`, PRISM exports a writable `PRISM_ARTIFACTS_DIR` inside scratch. Any file written there (e.g. `.gds`, `.spice`, `.pex.spice`, `.json`) is deterministically SHA-256 hashed, cross-checked against matching keys in `measurement.artifacts`, and archived immutably outside the chip repository.
- **No self-reported pass flags**: Never trust Builder-editable `drc_clean`/`lvs_clean`/`functional_pass` booleans inside `workspace/cells/*`. Oracles must invoke real EDA tools (`ngspice`, `iverilog`, `magic`, `netgen`, `klayout`, `librelane`, etc.) and emit real measurements.
- **SPICE hygiene**: Use `prism spice-check <file>` (or `prism_core.spice_guard`) inside SPICE oracles to reject command injection (`.control`, `.include`, `.lib`), negative dimensions, and unauthorized ideal primitives.

## Required Schemas

### 1. L1 Walking Skeleton (`verify/run_l1.py` → `prism.l1-measurement/v1`)

Required keys:
- `schema`: `"prism.l1-measurement/v1"`
- `recipe`: string (e.g. `"l1-skeleton/v1"`)
- `corners`: non-empty unique string array (e.g. `["tt"]`)
- `metrics`: non-empty map of `string -> int`
- `blockers`: unique string array (empty `[]` means ready; non-empty blocks HG1)
- `raw_sha256`: 64-hex SHA-256 of primary raw measurement log/data
- `visuals`: unique string array of generated visual filenames (may be `[]`)

Optional keys:
- `toolchain_provenance`: object (`declaration_sha256`, `pdk_id`, `pdk_recipe`, `pdk_revision`, `pdk_root`, `tools`, `containers`)

### 2. Work Atomic Gate (`verify/run_work.py` → `prism.work-measurement/v1`)

Required keys:
- `schema`: `"prism.work-measurement/v1"`
- `work`: Work ID matching `^W_[A-Za-z0-9_]+$` (read from `PRISM_WORK_ID`)
- `recipe`: string matching `governance/plan.json` `atomic_gates.<WorkID>.recipe`
- `corners`: non-empty unique string array covering `atomic_gates.<WorkID>.corners`
- `checks`: non-empty map of `check_id -> "Pass" | "Fail"` covering `atomic_gates.<WorkID>.required_checks`
- `metrics`: map of `string -> int` (all integers; no floats)
- `budget_usage`: non-empty map of `axis -> nonnegative int` covering `atomic_gates.<WorkID>.budget_axes`
- `artifacts`: map of `artifact_name -> 64-hex sha256`

Optional keys:
- `check_bindings`: list of `{check, dut_sha256, planned, executed, failed[, tb_sha256]}`
- `assumptions`: list of `{id, summary, verified}`
- `published_ports`: string-keyed canonical JSON object for Merkle Early Cutoff
- `toolchain_provenance`: object matching declared `governance/toolchain.json`

> Note: `visuals` is valid on `prism.l1-measurement/v1`, **not** on `prism.work-measurement/v1`.

### 3. Top Integration Gate (`verify/run_integration.py` → `prism.integration-measurement/v1`)

Declared optionally in `governance/plan.json` under `integration_gate` (`oracle_cmd`, `recipe`, `corners`, `required_checks`, optional `node`):

Required keys:
- `schema`: `"prism.integration-measurement/v1"`
- `node`: Integration node ID (e.g. `"I_top"`)
- `recipe`: string matching `plan.integration_gate.recipe`
- `corners`: non-empty unique string array covering `plan.integration_gate.corners`
- `checks`: non-empty map of `check_id -> "Pass" | "Fail"` covering `plan.integration_gate.required_checks`
- `metrics`: map of `string -> int`
- `artifacts`: map of `artifact_name -> 64-hex sha256` (e.g. `final_gds`, `extracted_netlist`, `ci_signoff`)

Optional keys:
- `check_bindings`, `assumptions`, `toolchain_provenance`

## Pre-HG1 Control Fixtures (`verify/fixtures/`)

- Place positive and negative fixtures under `verify/fixtures/<WorkID>/{good,bad}/` (or per-check `verify/fixtures/<WorkID>/checks/<check_id>/{good,bad}/`).
- Paths inside `{good,bad}/` may mirror the relative path under `workspace/cells/<WorkID>/` (including subdirectories such as `rtl/top.v`). Make sure a whole-Work `good/` fixture covers every file in `write_scope` that the oracle reads, otherwise stale workspace files remain unoverlaid.
- Downstream Works that depend on an upstream Work may set `"pre_hg1_control_mode": "negative_only"` and `"pre_hg1_negative_only_reason": "..."` in `governance/plan.json` to require `bad/` controls before HG1 while deferring `good/` until post-HG1 implementation.
