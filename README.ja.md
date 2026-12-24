# PRISM チップテンプレート（v1 汎用 Mixed-Signal）

[English](README.md) | 日本語

PRISM 本体（[prism](https://github.com/eleva4890/prism)）のコードを一切変更せずに、任意の Mixed-Signal IC を開発・検証するための汎用チップテンプレートです。

## ディレクトリ構成

- `prism.json` — 異ベンダーモデル体制（`prism-architect`, `prism-builder`, `prism-reviewer`）と外部 PRISM CI の固定 SHA。
- `governance/` — HG1 で凍結する契約・計画正本（`dag.yaml`, `contract.json`, `budget.yaml`, `floorplan.yaml`, `plan.json`）。
- `verify/` — チップ固有の検証オラクル（`run_l1.py`, `run_work.py`、テストベンチ）。HG1 凍結コミットから PRISM が読出専用で隔離実行します。
- `workspace/cells/<WorkID>/` — 設計対象（DUT）。HG1 凍結後に Builder エージェントが書き込みを許される唯一の `write_scope` です。

## クイックスタート

1. 本テンプレートから新しいチップリポジトリを作成する。
2. `governance/`（DAG・物理予算・契約・`plan.json` の計算資源上限と撤退条件）をチップ仕様に合わせて編集する。
3. `verify/run_l1.py` と `verify/run_work.py` に、対象 PDK / EDA ツール（SKY130A、IHP SG13G2、GF180MCU 等）の測定処理を接続する。
4. Pre-HG1 ベースラインをコミットし、L1 Walking Skeleton と HG1 Dossier を生成して HG1 を承認（`prism hg1-trustful` または `prism hg1-yubikey`）する。
5. `workspace/cells/<WorkID>/` 内で Work 探索を回し、3 層 HG2 Dossier でテープアウト最終裁定を行う。
