# Chip Verification Oracles (`verify/`)

This directory holds your chip-specific testbenches and measurement scripts.
PRISM freezes `governance/` and `verify/` at **HG1** and executes these scripts
strictly from the HG1-frozen commit inside a read-only sandbox. Builders cannot
modify anything under `verify/` or `governance/`.

## Contracts

1. **`verify/run_l1.py`** — emits a single JSON object matching `prism.l1-measurement/v1`:
   - `schema`, `recipe`, `corners`, `metrics` (int map), `blockers` (string list), `raw_sha256`, `visuals`
2. **`verify/run_work.py`** — reads `PRISM_WORK_ID` and `workspace/cells/<WorkID>/...`, and emits a single JSON object matching `prism.work-measurement/v1`:
   - `schema`, `work`, `recipe`, `corners`, `checks` (`Pass`/`Fail` map), `metrics` (int map), `budget_usage` (nonnegative int map), `artifacts` (SHA-256 map)

## Connecting a Real PDK / EDA Flow

Replace the placeholder logic in `run_l1.py` / `run_work.py` with calls to your
pinned EDA environment (e.g. `ngspice`, `Yosys`, `Icarus Verilog`, `Magic`, `KLayout`, `Netgen`)
using your target PDK (SKY130A, IHP SG13G2, GF180MCU, etc.). PRISM itself requires zero changes.
