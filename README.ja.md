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

## Rev.5.3.3 の保証範囲

**HG2 の再測定では、最終 GDS・抽出ネットリスト・通常の測定原本をバイト単位で照合します。** 同じ数値でも原本の時刻だけが変われば不一致です。数値許容差の対象は凍結した測定量に限ります。

### Rev.5.3.2 で確認した範囲

隔離した WSL 環境で新規導入と旧版からの更新を確認しました。同期の前後で `governance/`、`verify/`、`workspace/` の内容は変わらず、Pi は一時承認でオフライン起動しました。永続的な信頼設定は変更していないため、単独の `doctor --strict` では `project_trust` だけが未通過です。

テンプレートの CI は配布設定を確認します。派生チップの実測には、案件で固定した EDA と PDK を備えた Runner が必要です。合成 DAC4 では、既定の Runner は測定前に停止しました。ローカルの対照試験 6 件は合格しましたが、同じ GDS から再抽出した PEX 原本は一致せず、正式な HG2 審査には進んでいません。

## クイックスタート

> **外部サービスの利用**　外部送信には事前の許可が必要です。PRISM は料金・トークン数・CPU 時間の上限を管理しません。各サービスの利用上限を確認し、使用量を監視してください。

1. Linux の専用パスに `git clone --origin upstream https://github.com/eleva4890/prism-chip-template-public.git "$CHIP"` で取得し、`cd "$CHIP"` で移動します。`origin` にはチップ専用リポジトリだけを登録します。外部送信には許可が必要です。
2. `pi --offline --list-models` で手元環境の認証済みモデルを確認し、`prism.json` の `models`（異ベンダー Reviewer 必須。仮のモデル名がある前提にしない）と `ci_sha`（`eleva4890/prism-ic` の 40 桁固定 SHA）を更新したうえで、`prism sync --root .` を実行し、`.pi/pi-extensible-workflows/settings.json`（`modelAliases`）・`workflows/*.js`・SHA 固定版 `.github/workflows/prism-ci.yml` を生成する。
   - インタビューを終えて `intent.json` をチップ外に保存します。省略は人間が明示した場合に限ります。審議の前に、許可した範囲で Architect が手順 3～4 を準備します。雛形の成立性試算だけでは対象チップの成立性を確認できません。
   - `prism doctor --strict --root .` で導入状態を、`prism doctor --worker --root .` で独立審議の隔離環境を確認します。Pi の一時的な `--approve` はその起動に限ります。単独の診断結果や HG1・HG2 の承認には影響しません。
3. `governance/`（DAG・物理予算と予備枠・契約・Work ごとの試行上限と撤退条件・長時間の EDA 向け `timeouts: {oracle_sec, evidence_sec}`・`regret_policy`）をチップ仕様に合わせて編集する。
   - *`budget.yaml` の `reserve` と `reserve_policy` の関係*：`reserve` は `A_budget_check` の配分保存則（`sum(allocations) + reserve <= total`）で使う実数余白、`reserve_policy` は Pre-HG1 成立性検証の予備率基準です（CLI／ワークフロー引数は 15% 以上の厳格化のみ可）。固定シャトル枠や固定構造物がある場合は `reserve` を配分と整合させたうえで、`governance/budget.yaml` 内に凍結 `reserve_policy`（`min_reserve_permille`・軸別 `per_axis_min_reserve_permille`・対象名付き `fixed_committed: {<axis>: {amount: <int>, target: "<構造物名>"}}`・必須 `rationale`）を宣言します。`HG1_REVIEW.md` には軸ごとの**補正前の実余白**・固定分・補正後余白・適用基準が必ず併記されます。
4. `verify/run_feasibility.py`、`verify/run_l1.py`、`verify/run_work.py` に、対象 PDK / EDA ツール（SKY130A、IHP SG13G2、GF180MCU 等）の事前成立性試算と実測パーサを接続する。初期状態の `run_l1.py`・`run_work.py` は **既定で Fail（fail-closed）** となっており、Builder が編集できる `design.json` の自己申告だけでは通過しません。
   - *読出専用スクラッチと `.spiceinit`（OSDI / PDK 読み込み）*：PRISM はオラクル実行用スクラッチ全体を読出専用（`0o400`/`0o500`）かつ空の `HOME=.oracle_home` で起動します。IHP SG13G2 のように `.spiceinit` や OSDI 読み込みが必要な PDK では、オラクルスクリプト内で書き込み可能な `/tmp` 配下の一時ディレクトリを作成し、そこに `.spiceinit` を配置して `ngspice` を実行してください。
   - *HG1 前の未実装チップでの検証*：`verify/fixtures/<WorkID>/{good,bad}/`（Work 一括）または **チェック別** `verify/fixtures/<WorkID>/checks/<check_id>/{good,bad}/`（アナログ回路でレイアウト完成前に回路図チェックと小型 DRC/LVS 見本を独立検証可能）、および任意で `verify/fixtures/L1/{good,bad}/` に凍結フィクスチャを配置します。フィクスチャは凍結ハッシュに含まれますが、実行時の隔離ディレクトリには一切マウントされず、並列で対照試験を行ったうえで未実装 Work を `unimplemented_works` に記録します。HG1 後の Atomic Gate は引き続き未実装 Work を厳格に不合格とします。
   - `prism hg1-precheck --root . --intent /abs/path/outside-chip/intent.json --json` で要求の対応と不足を確認します。`prism work-controls --root . --work W_analog --check drc --diagnostic --json` は指定した対照だけを試します。実際の Work と検査名に置き換えてください。どちらも正式証拠には使えません。
5. `governance/` と `verify/` をコミットし、`prism ralplan-evidence --root . --json` の `blocked_reasons` を解消してから審議に進みます。Pi `workflows/pre-hg1.js` に `{"intent_path": "/abs/path/outside-chip/intent.json"}` または `{"skip_interview": true}` を渡し、`ralplan.json` はチップ外に保存します。HG1 凍結には機械検査の合格と独立審議の完了、`hg1_manifest.json` の束縛、`prism hg1-dossier` に対する人間の署名承認（`trustful` 端末鍵または `Strict` YubiKey WebAuthn）が必要です。
   - *開発ダッシュボード*：Pi 内で `/prism-dashboard`、または単独で `prism dashboard --root .` を実行すると最新状態と停止理由を確認できます。
   - *旧版からの移行*　未凍結の汎用 `chip` 案件は原本を保存し、同じ版の導入手順で設定と固定 SHA を更新して `prism sync --root .` を実行します。凍結済み案件は固定版で継続し、固定参照設計（`undine`）の `mode` は変更しません。
6. HG1 の凍結・有効化と署名済み検証器の同期後、`PRISM_EPOCH_LEDGER` を契約に束縛したチップ外の試行台帳に設定します。下記は本人の台帳を使う場合の例です。`REPO_ID` は数値のリポジトリ ID、`HG1_SHA` は凍結コミットです。隔離 Worker は `--repo-id` に加えて `--freeze-attestation` で署名済みの証明を渡します。`--trial-ledger` は別の探索履歴です。
   ```bash
   prism oracle-dag --root . --repo-id "$REPO_ID" --frozen "$HG1_SHA" --receipts-in ../receipts.json --receipts-out ../receipts.json --trial-ledger ../trials.jsonl --json
   ```
7. 3 層 HG2 Evidence Graph・ベイズ期待後悔分析・認知 TRR レビュー資料（`prism hg2-dossier`）を生成し、最終ハードウェア署名裁定を行う。

## RALPLAN v2

`prism.ralplan/v2` の `REVIEW_COMPLETE` は独立審議の完了を示します。`ralplan-check` も通過したら、`HG1_REVIEW.md` で中断した回を含む全巡の記録を確認します。REVISE・REJECT や検証器への重大な異議も設計責任者に提示してください。v1 記録には再審議が必要です。

チャットで着工を承認する場合は、本人に対象をすべて示し、明示的な受容を確認します。`owner_assumption_count` が 1 以上なら、未確定前提と重大異議の両方を含む `--accept-review-dissent <review_acceptance_sha256>` を使用します。未確定前提がなく `review_dissent_count` が 1 以上なら `--accept-review-dissent <review_dissent_sha256>` を使用します。必須検査や HG2 の履行条件は免除されません。

## 新しい案件で設計契約を準備する

設計契約に対応した Engine で新しく HG1 を凍結するときは、面接・診断の後で `governance/plan.json` に必須要求と Corner ごとの検査、方式（`deterministic` または固定シードの `mc`）、校正入力を記載します。CPU時間は参考値です。鍵と認証付き試行台帳はチップ外に保管します。Work 開始前に管理者が保護ブランチ `prism/verification/epoch-1` に署名済みの検証器を配布し、ローカルと CI を同期します。変更時は進行中の Work PR の再検査が終わるまでマージを止めます。本体の同じ版にある `docs/rev51-design-contract.ja.md` と `packages/prism-cli/tests/test_rev51_contract.py` の `make_plan` を参照してください。既存の凍結案件は固定版で継続します。

## チップ側の準備

`hg1-precheck` でWork・統合対照と `signoff_plot_plan` の軸・条件を確認します。必要な図と検証義務は署名前に契約へ反映してください。`prism_review.json` では `contract:` 付きの義務IDを含む全項目を照合します。正式成果物名の例は `final_gds.gds` と `extracted_netlist.spice` です。出力例は固定Engineの `docs/rev51-design-contract.ja.md` を参照してください。配布ピン更新でコミットが変わると再審議が必要です。

PDK・EDA は管理者が選び、`governance/toolchain.json` と同じ環境を一時ランナーに用意します。CI の管理設定に `PRISM_CI_SHA`、`PRISM_EDA_RUNNER`、`PRISM_CI_TIMEOUT_MINUTES` を登録します。凍結前で配布ブランチが存在しない間だけ `PRISM_FROZEN=false` を指定できます。凍結時に解除し、`prism/verification/epoch-1` の更新を管理者に限定します。

Interview後に要求IDと検査を対応付け、設計契約を準備します。雛形の成立性レポートには実測値がありません。実回路固有の検査に置き換えてください。

HG1は、リスクと検証責任を明らかにして設計開始を判断する場です。全員の賛成や指摘ゼロを待ちません。機械検査に不足があれば修正します。反対意見は原票とともに示し、重大異議と未確定前提の受容は承認者に委ねます。

後工程の LVS・PEX も `required_checks` に登録すれば HG1 前に小型対照が必要です。製品の最終 GDS と抽出後性能は HG2 で確認します。
