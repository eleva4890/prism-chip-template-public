# PRISM チップテンプレート（v1 汎用 Mixed-Signal）

[English](README.md) | 日本語

PRISM 本体（[prism-ic](https://github.com/eleva4890/prism-ic)）のコードを一切変更せずに、任意の Mixed-Signal IC を高速・高品質に開発・検証するための汎用チップテンプレートです。

## ディレクトリ構成

- `prism.json` — 異ベンダーモデル体制（`prism-architect`, `prism-builder`, `prism-reviewer`）と外部 PRISM CI 参照。
- `governance/` — HG1 で凍結する契約・計画正本（`dag.yaml`, `contract.json`, `reserve` と `eco.allowed_pairs` を含む `budget.yaml`, `floorplan.yaml`, ベイズ後悔設定 `regret_policy` を含む `plan.json`）。
- `verify/` — チップ固有の検証オラクル（`run_feasibility.py`, `run_l1.py`, `run_work.py`、テストベンチ）。HG1 凍結コミットから PRISM が読出専用（`0o400`/`0o500`）で隔離実行します。
- `.agents/skills/prism-pre-hg1/SKILL.md` — エージェント用 Pre-HG1 標準ワークフロースキル（`prism-interview` 6 次元仕様明確化 → Feasibility Study と Walking Skeleton を内包した `prism-ralplan` 合意ループ → `[HG1]` PDR 着工決裁シート生成）。
- `workspace/cells/<WorkID>/` — 設計対象（DUT）。HG1 凍結後に Builder エージェントが書き込みを許される唯一の `write_scope` です。
- `.github/workflows/prism-ci.yml` — PR ごとに `eleva4890/prism-ic/.github/workflows/prism-chip-gate.yml` を呼び出して L1 または並列 Work DAG を独立検証する Reusable CI 設定。

## クイックスタート

1. 本テンプレートから新しいチップリポジトリを作成する。
2. `governance/`（DAG・物理予算と予備枠・契約・`plan.json` の計算資源上限と `regret_policy`）をチップ仕様に合わせて編集する。
3. `verify/run_feasibility.py`、`verify/run_l1.py`、`verify/run_work.py` に、対象 PDK / EDA ツール（SKY130A、IHP SG13G2、GF180MCU 等）の事前成立性試算と測定処理を接続する。
4. Pre-HG1 パイプライン（`prism interview-check` → `prism ralplan-evidence` → 異ベンダー Critic 監査 → `prism hg1-dossier`）を実行し、物理バジェット余白（`>= 15%`）・Walking Skeleton 貫通・テストベンチ抜け穴ロックを確認したうえで HG1 を署名承認（`trustful` 端末鍵または `Strict` YubiKey WebAuthn）する。
5. `workspace/cells/<WorkID>/` 内で並列 Work ウェーブ実行（Merkle Early Cutoff・外部 Trial Ledger 記録・Meso Level-1 余剰移譲の自動提案付き）を回す：
   ```bash
   prism oracle-dag --root . --frozen <HG1_SHA> --receipts-in ../receipts.json --receipts-out ../receipts.json --trial-ledger ../trials.jsonl --json
   ```
6. 3 層 HG2 Evidence Graph・ベイズ期待後悔分析・認知 TRR レビュー資料（`prism hg2-dossier`）を生成し、最終ハードウェア署名裁定を行う。
