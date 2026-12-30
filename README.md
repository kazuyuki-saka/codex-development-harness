# Codex Development Harness

Codex向けの開発スキル13件と共通資料を一つのプラグインとして配布します。マーケットプレイスとプラグインはどちらも `codex-development-harness` です。

## 配布元の準備

旧版から移行するときは、旧プラグインのディレクトリを新版と入れ替えます。専用GitリポジトリのルートにZIPの中身を展開し、隠しディレクトリを含めて次の3点を登録します。プラグイン単体のフォルダーだけではカタログを検出できません。

- `.agents/plugins/marketplace.json` は配布カタログです。
- `plugins/codex-development-harness/` は定義と13スキル・共通資料を含む本体です。
- `README.md` は本手順です。

GitHubの非公開リポジトリを使う場合は、利用者に読み取り権限を付け、導入環境からGitで取得できることを確認します。検証したコミットにタグを付けます。

## 利用者の操作

Codex CLIで、次のいずれか一方を実行します。GitHubから導入する場合は、配布元にこの構成が反映されていることを確認します。特定のタグを指定する場合はコマンドの末尾に `--ref タグ名` を追加します。

```sh
codex plugin marketplace add kazuyuki-saka/codex-development-harness
```

ZIPをローカルで試す場合は、専用の場所に展開してこのREADMEがあるディレクトリで実行します。

```sh
codex plugin marketplace add "$PWD"
```

次にプラグインを導入します。

```sh
codex plugin add codex-development-harness@codex-development-harness
codex plugin list --json
```

開発対象のリポジトリで新規セッションを開き、`/skills` で確認します。例として `$codex-development-harness:project-manager` を選択してください。共通資料の参照はインストール先のスキルパスを基準にします。開発対象にある従来版と併用する場合は、名前空間と版を確認してください。従来版の削除は自動では行いません。

## 導入先との境界

スキルの認識に `AGENTS.md` の追記は不要です。プラグインの導入だけで、すべての依頼にスキルが適用されるわけではありません。配布元と利用版は上記の一覧の `marketplaceSource` と `version` で確認できます。

### システム開発で毎回スキルを使う場合（任意）

導入先の `AGENTS.md` に、[推奨記載例](plugins/codex-development-harness/skills/_shared/install.md#agentsmd-の推奨記載例) の指示を追加してください。対象となる依頼と着手時の手順を指定できます。プロジェクト固有の起動・検証手順も導入先で管理します。配布プラグインは導入先の `AGENTS.md` を作成・上書きしません。

各スキルが [共通作業契約](plugins/codex-development-harness/skills/_shared/work-contract.md) への参照を管理します。導入先にはプラグイン名と作業方針を記載すれば、内部ファイルの移動やインストール先の変更に合わせて指示を書き換える手間を省けます。

検査にはGitとPython 3が必要です。[検査手順](plugins/codex-development-harness/skills/_shared/impact-check.md)のCI例は任意です。フックやコンテナ設定の追加、外部サービスの設定変更は行いません。

更新前には新しい配布版と変更点を確認してください。配布元の一覧更新後も、インストール済みの版を別途確認します。削除する場合は `codex plugin remove codex-development-harness@codex-development-harness` を実行し、他に利用するプラグインがない場合だけ `codex plugin marketplace remove codex-development-harness` を実行します。
