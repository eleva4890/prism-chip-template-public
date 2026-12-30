# PRISM チップテンプレート（v1 汎用 Mixed-Signal）

[English](README.md) | 日本語

PRISM 本体（[prism-ic](https://github.com/eleva4890/prism-ic)）のコードを一切変更せずに、任意の Mixed-Signal IC を高速・高品質に開発・検証するための汎用チップテンプレートです。

## ディレクトリ構成

- `prism.json` — 異ベンダーモデル体制（`prism-architect`, `prism-builder`, `prism-reviewer`）と外部 PRISM CI 参照。
- `governance/` — HG1 で凍結する契約・計画正本（`dag.yaml`, `contract.json`, `reserve` と `eco.allowed_pairs` を含む `budget.yaml`, `floorplan.yaml`, ベイズ後悔設定 `regret_policy` を含む `plan.json`）。
- `verify/` — チップ固有の検証オラクル（`run_feasibility.py`, `run_l1.py`, `run_work.py`、テストベンチ）。HG1 凍結コミットから PRISM が読出専用（`0o400`/`0o500`）で隔離実行します。
- `.agents/skills/prism-pre-hg1/SKILL.md` — エージェント用 Pre-HG1 標準ワークフロースキル（`prism-interview` 6 次元仕様明確化 → Feasibility Study と Walking Skeleton を内包した `prism-ralplan` 審議 → `[HG1]` PDR 着工決裁シート生成）。
- `workspace/cells/<WorkID>/` — 設計対象（DUT）。HG1 凍結後に Builder エージェントが書き込みを許される唯一の `write_scope` です。
- `.github/workflows/prism-ci.yml` — PR ごとに SHA 固定の PRISM ワークフローを呼び出します。[公式配布元](https://github.com/eleva4890/prism-chip-template-public)だけが **Template integrity** で生成物の整合性を確認し、`governance/`・`verify/`・`workspace/` の変更を拒否します。配布検査ではチップの合否を判定しません。派生リポジトリでは PDK・EDA が未設定でも、従来どおり Pre-HG1 L1 または Post-HG1 Work DAG の検査を行います。

## クイックスタート

> **計算資源と費用に関する注意**　PRISM で予算を設定しても、AI による設計探索や検証の繰り返しで計算資源を浪費し、想定外の API 料金が発生するおそれがあるため、各サービスの利用上限を事前に確認し、実行中も使用量を監視してください。

1. 本テンプレートから新しいチップリポジトリを作成する。
2. `pi --offline --list-models` で手元環境の認証済みモデルを確認し、`prism.json` の `models`（異ベンダー Reviewer 必須。仮のモデル名がある前提にしない）と `ci_sha`（`eleva4890/prism-ic` の 40 桁固定 SHA）を更新したうえで、`prism sync --root .` を実行し、`.pi/pi-extensible-workflows/settings.json`（`modelAliases`）・`workflows/*.js`・SHA 固定版 `.github/workflows/prism-ci.yml` を生成する。
   - インタビューを終えて `intent.json` をチップ外に保存します。省略は人間が明示した場合に限ります。審議の前に、許可した範囲で Architect が手順 3～4 を準備します。雛形の成立性試算だけでは対象チップの成立性を確認できません。
3. `governance/`（DAG・物理予算と予備枠・契約・`plan.json` の計算資源上限・長時間の EDA 向け `timeouts: {oracle_sec, evidence_sec}`・`regret_policy`）をチップ仕様に合わせて編集する。
   - *`budget.yaml` の `reserve` と `reserve_policy` の関係*：`reserve` は `A_budget_check` の配分保存則（`sum(allocations) + reserve <= total`）で使う実数余白、`reserve_policy` は Pre-HG1 成立性検証の予備率基準です（CLI／ワークフロー引数は 15% 以上の厳格化のみ可）。固定シャトル枠や固定構造物がある場合は `reserve` を配分と整合させたうえで、`governance/budget.yaml` 内に凍結 `reserve_policy`（`min_reserve_permille`・軸別 `per_axis_min_reserve_permille`・対象名付き `fixed_committed: {<axis>: {amount: <int>, target: "<構造物名>"}}`・必須 `rationale`）を宣言します。`HG1_REVIEW.md` には軸ごとの**補正前の実余白**・固定分・補正後余白・適用基準が必ず併記されます。
4. `verify/run_feasibility.py`、`verify/run_l1.py`、`verify/run_work.py` に、対象 PDK / EDA ツール（SKY130A、IHP SG13G2、GF180MCU 等）の事前成立性試算と実測パーサを接続する。初期状態の `run_l1.py`・`run_work.py` は **既定で Fail（fail-closed）** となっており、Builder が編集できる `design.json` の自己申告だけでは通過しません。
   - *読出専用スクラッチと `.spiceinit`（OSDI / PDK 読み込み）*：PRISM はオラクル実行用スクラッチ全体を読出専用（`0o400`/`0o500`）かつ空の `HOME=.oracle_home` で起動します。IHP SG13G2 のように `.spiceinit` や OSDI 読み込みが必要な PDK では、オラクルスクリプト内で書き込み可能な `/tmp` 配下の一時ディレクトリを作成し、そこに `.spiceinit` を配置して `ngspice` を実行してください。
   - *HG1 前の未実装チップでの検証*：`verify/fixtures/<WorkID>/{good,bad}/`（Work 一括）または **チェック別** `verify/fixtures/<WorkID>/checks/<check_id>/{good,bad}/`（アナログ回路でレイアウト完成前に回路図チェックと小型 DRC/LVS 見本を独立検証可能）、および任意で `verify/fixtures/L1/{good,bad}/` に凍結フィクスチャを配置します。フィクスチャは凍結ハッシュに含まれますが、実行時の隔離ディレクトリには一切マウントされず、並列で対照試験を行ったうえで未実装 Work を `unimplemented_works` に記録します。HG1 後の Atomic Gate は引き続き未実装 Work を厳格に不合格とします。
5. `governance/` と `verify/` をコミットし、`prism ralplan-evidence --root . --json` の `blocked_reasons` を解消してから審議に進みます。Pi `workflows/pre-hg1.js` に `{"intent_path": "/abs/path/outside-chip/intent.json"}` または `{"skip_interview": true}` を渡し、`ralplan.json` はチップ外に保存します。HG1 凍結には RALPLAN 合意、`hg1_manifest.json` の束縛、`prism hg1-dossier` に対する人間の署名承認（`trustful` 端末鍵または `Strict` YubiKey WebAuthn）が必要です。
   - *開発ダッシュボード*：Pi 内で `/prism-dashboard`、または単独で `prism dashboard --root .` を実行すると最新状態と停止理由を確認できます。
   - *旧テンプレートからの移行*：`prism.json` の `mode` を `"chip"`、`ci_sha` を 40 桁固定 SHA に直してから `prism sync --root .` を実行します。
6. `workspace/cells/<WorkID>/` 内で並列 Work ウェーブ実行（Merkle Early Cutoff・外部 Trial Ledger 記録・Meso Level-1 余剰移譲の自動提案付き）を回す：
   ```bash
   prism oracle-dag --root . --frozen <HG1_SHA> --receipts-in ../receipts.json --receipts-out ../receipts.json --trial-ledger ../trials.jsonl --json
   ```
7. 3 層 HG2 Evidence Graph・ベイズ期待後悔分析・認知 TRR レビュー資料（`prism hg2-dossier`）を生成し、最終ハードウェア署名裁定を行う。

## RALPLAN v2

`prism.ralplan/v2` の `REVIEW_COMPLETE` は監査の実施完了を示します。`ralplan-check` が合格したら、REVISE・REJECT・Oracleの重大指摘を含め、全巡の記録を `HG1_REVIEW.md` で所有者に提示してください。`review_dissent_count` が正の場合、チャット承認には本人の明示的な一括受容と、対象に一致する `--accept-review-dissent <review_dissent_sha256>` が必要です。必須検査とHG2の合否条件は免除されません。v1記録を移行するには再審議してください。

## 新しい案件で設計契約を準備する

設計契約に対応した Engine で新しく HG1 を凍結するときは、面接・診断の後で `governance/plan.json` に必須要求と Corner ごとの検査、方式（`deterministic` または固定シードの `mc`）、校正入力を記載します。CPU時間は参考値です。鍵と会計台帳はチップ外に保管します。Work 開始前に管理者が保護ブランチ `prism/verification/epoch-1` に署名済みの検証器を配布し、ローカルと CI を同期します。変更時は進行中の Work PR の再検査が終わるまでマージを止めます。本体の同じ版にある `docs/rev51-design-contract.ja.md` と `packages/prism-cli/tests/test_rev51_contract.py` の `make_plan` を参照してください。既存の凍結案件は固定版で継続します。

## チップ側の準備

PDK・EDA は管理者が選び、`governance/toolchain.json` と同じ環境を一時ランナーに用意します。CI の管理設定に `PRISM_CI_SHA`、`PRISM_EDA_RUNNER`、`PRISM_CI_TIMEOUT_MINUTES` を登録します。凍結前で配布ブランチが存在しない間だけ `PRISM_FROZEN=false` を指定できます。凍結時に解除し、`prism/verification/epoch-1` の更新を管理者に限定します。

Interview後に要求IDと検査を対応付け、設計契約を準備します。雛形の成立性レポートには実測値がありません。実回路固有の検査に置き換えてください。

HG1は、リスクと検証責任を明らかにして設計開始を判断する場です。全員の賛成や指摘ゼロを待ちません。機械検査に不足があれば修正します。反対意見は原票とともに示し、重大異議と未確定前提の受容は承認者に委ねます。

後工程の LVS・PEX も required_checks に登録すれば HG1 前に小型対照が必要です。製品の最終 GDS と抽出後性能は HG2 で確認します。
