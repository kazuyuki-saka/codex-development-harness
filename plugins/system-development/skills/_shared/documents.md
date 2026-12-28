# 文書の配置・正本・更新

パスは開発対象のプロジェクトルートを基準にする。既存の規約・資料が有効なら移動・複製せず、索引で以下の概念との対応を示す。資料は必要時だけ作る。

## 配置と担当

以下は文書ごとの責任と使う専門手順を示す。メインが直接作業する場合は正本と索引を自分で更新する。子に委譲した場合だけ変更内容を受け取り統合する。

`docs/index.md` はシステムID、docsルート、コードルート、関連リポジトリの対応表。`docs/systems/<system-id>/` を標準の個別ルートとする。

| 個別ルート内 | 正本の内容 | 担当 |
|---|---|---|
| `index.md` | 短い概要、領域へのリンク、活動中のタスク、重大な未決、再開先 | PM。逐次・並列とも専門担当は更新案を返す |
| `project.md` | 目的・対象外、業務/技術/運用の判断者、環境、コマンド、進捗の正本、実行方針 | PM |
| `tech-stack.md` / `architecture.md` | 採用技術・バージョン方針・選定理由、全体構成・境界 | PMが管理、指定した専門担当が設計内容を作成 |
| `work/active/<change-id>/discovery.md` | 発言と意図、仮説、対話で確認したこと、未決と再開の問い | product-partner |
| `tasks/<task-id>.md` | 範囲、依存、基準版、状態、完了条件、証拠 | PMが全体管理、担当が作業事実を更新 |
| `requirements/` / `features/<feature-id>/spec.md` | 横断要件・業務ルール / 機能の受入条件 | requirements |
| `ui/` / `features/<feature-id>/ui.md` | 共通UI方針 / 機能画面・操作・状態と理由 | ui-design |
| `work/active/<change-id>/prototypes/<prototype-id>/` | 操作可能モック、対象の問い・版・確認結果 | ui-design |
| `features/<feature-id>/design.md` / `shared/` | 現在の機能設計意図 / 共通コードの利用契約と意図 | feature-implementation / shared-implementation |
| `database/` / `infrastructure/` | 永続データ設計・移行 / 環境・構成・構築手順 | database / infrastructure |
| `decisions/<decision-id>.md` | 横断的な重要判断と理由・置き換え関係（ADR） | PMが配置と整合を管理、判断を担う専門担当が内容を作成 |
| `reviews/` / `tests/` | 指摘・解消確認 / 検証計画・対象版・結果 | review / testing（実装者の基本検証はタスクから参照可） |
| `deployment/policy.md` / `deployment/runbook.md` / `deployment/releases/<release-id>.md` | 実施条件 / 反映・戻し手順 / 実施証拠 | deployment。判断者・権限はproject参照 |
| `operations/runbook.md` / `operations/incidents/<id>.md` / `operations/retirement.md` | 稼働運用 / 障害事実と復旧 / 廃止 | operations |

システム全体の非機能要求とデータ利用目的はrequirementsに置き、実現方式と混同しない。API形状・スキーマ・設定・処理の定義はコード/OpenAPI/マイグレーション/IaC等を参照し、手書きで複製しない。複製はコードと食い違っても気づけず、誤った正本として読まれるため。

## 全体像と作業資料

全体索引から目的・対象範囲、主要機能/システム/外部サービスの役割、依存とデータの流れ、コード/環境/正本の所在、進行中変更と重要な未決を把握できるようにする。PMが全体整合を管理し専門担当が内容を更新する。単一/複数リポジトリ、モノレポなどの形態を前提にしない。

構成はarchitecture、現在の状況はindex/タスクを正本にする。複数対象に共通する構成資料は必要ならdocs直下に置き、既存資料へリンクする。小規模なら統合し、配置図やrepository-mapの作成を必須にしない。境界・依存・所在・反映単位を変えたときは全体資料への影響も確認する。

案件の対話・提供資料・モックは [作業資料の保管契約](working-materials.md) に従い集約する。正式資料と根拠は削除対象から分離する。ベースデザインの参照情報は `ui/base-design.md` 等の永続する正本へ置く。環境方針は [環境区分](environment-policy.md) に従いprojectから参照する。

## スキルの配置固有情報

バンドル定義はパッケージ名・構成など、コピーしても変わらない情報を持つ。現在の作業コピーが原本か導入先かはバンドルから判断しない。

開発対象で配布プラグインを使う場合は「導入先」として扱う。導入先のAGENTSへの記載は不要。project.mdには文書規約版、ローカル差分、スキル改善候補リストの場所を記録する。改善候補リストは配置ごとの情報であり、スキルの配置先の外に置く。共通原本の保守では、その原本のAGENTSの原本宣言と、改善の索引（既定は `docs/skill-system/index.md`）の配置情報を確認する。原本保守のためだけに架空のシステムやproject.mdを作らない。

docsはスキルと別に管理され、消えることがある。スキルはdocsの既存ファイルがなくても動き、必要な資料はひな形から初期状態を作る。docsが消えた場合は新規導入と同じに扱い、過去の内容を推測で復元しない。初期化と実行条件の再確定は分ける。現物から確認できた構成、別の正本や判断者から確認できた契約、未確認の事項を区別して記録し、反映経路・承認範囲・復旧手順など未確認の契約に依存する実行だけを保留する。調査・差分作成・手順案は進めてよい。権限や合意を記録の欠落から推定すると、承認されていない操作を実行するため。配置固有情報が欠ける・食い違う場合は原本を確認し、バンドルの存在やコピー先の場所から原本と推定しない。既存の資料配置を採用する場合も、この情報の正本を索引から示す。

## 索引と更新

- 索引は1〜2画面を目安にし、膨らんだ領域は領域別索引へ分ける。索引が長いと毎回の読み込みが増え、必要な正本への入口として機能しなくなるため。過去のタスク一覧や仕様本文を転記しない。
- 更新日時を根拠に内容が最新と決めつけない。対象正本と現コードを照合し、矛盾やリンク切れを直す。
- 委譲先は専門資料と索引の更新案をメインへ返し、メインがシステム索引へ統合する。スキル改善の原本索引もPMが統合する。
- Issue等を進捗の正本にするならprojectに記録し、tasksと二重管理しない。discoveryは正式仕様の本文を重複管理せず、正本への反映先を記す。合意の経緯・版・範囲の根拠は作業資料の保管契約に沿って残す。
- 仕様は自然言語を基本に、条件の組合せは決定表、状態変化は遷移表、数量制約は数式も使える。意味・適用条件・例外・理由の正確さと完全性を最優先し、次にAIが理解し変更を判断しやすい表現を選び、同等なら短くする。簡略化で欠落や曖昧さが生じる箇所は自然言語で残す。同じ内容を複数形式で重複させない。
- 機能仕様・設計・コード・テスト・判断は安定したIDやファイル/シンボル参照で結ぶ。行番号だけに依存しない。
- 重要判断には状態・根拠・判断者または委ねられた判断範囲を残す。合意対象の版と確認範囲を明示する。
- スキル改善記録は共通スキル原本の改善の索引と同じ場所（既定は `docs/skill-system/`）の `improvements/YYYY/MM/SI-YYYYMMDD-NNN.md`。個別システム資料とは分離する。

## 必要時に使うひな形

ひな形はコピー後、必要な項目だけ具体化する。未確定事項を創作して埋めない。

- [project](templates/project.md): 初回登録・導入。
- [discovery](templates/discovery.md): 曖昧な相談や中断する対話。
- [task](templates/task.md): 複数工程・担当が関わる作業。
- [spec](templates/spec.md): 機能の要求と受入条件。
- [design](templates/design.md): 機能・共通部の設計意図。
- [decision](templates/decision.md): 横断的な重要判断。
- [verification](templates/verification.md): 検証計画と結果。
- [release](templates/release.md): 環境への反映と運用引き継ぎ。
- [improvement](templates/improvement.md): スキル改善案件。
- [skill-system-index](templates/skill-system-index.md) / [improvement-candidates](templates/improvement-candidates.md): スキル改善の索引と改善候補リストの初期状態。
- [work-index](templates/work-index.md) / [closeout](templates/closeout.md): 案件資料の入口と完了整理。
- [prototype-review](templates/prototype-review.md): モックの基準と確認記録。
- [base-design](templates/base-design.md): 提供されたUIベースの参照と適用。
- [environments](templates/environments.md): 環境の目的・差分・反映契約への入口。
