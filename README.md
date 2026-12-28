# System Development

Codex向けの開発スキル13件と共通資料を一つのプラグインとして配布します。配布元のスキルに対し、プラグイン内の参照先、呼び出し名、導入とCIの説明を調整しています。

## 配布元の準備

専用GitリポジトリのルートにZIPの中身を展開し、隠しディレクトリを含めて次の3点を登録します。プラグイン単体のフォルダーだけではカタログを検出できません。

- `.agents/plugins/marketplace.json` は配布カタログです。
- `plugins/system-development/` は定義と13スキル・共通資料を含む本体です。
- `README.md` は本手順です。

GitHubの非公開リポジトリを使う場合は、利用者に読み取り権限を付け、導入環境からGitで取得できることを確認します。検証したコミットにタグを付けます。

## 利用者の操作

Codex CLIで、次のいずれか一方を実行します。GitHubの場合は OWNER と REPOSITORY を実際の値に置き換え、TAG には配布元のタグ名を指定します。

```sh
codex plugin marketplace add OWNER/REPOSITORY --ref TAG
```

ZIPをローカルで試す場合は、専用の場所に展開してこのREADMEがあるディレクトリで実行します。

```sh
codex plugin marketplace add "$PWD"
```

次にプラグインを導入します。

```sh
codex plugin add system-development@development-skills
codex plugin list --json
```

開発対象のリポジトリで新規セッションを開き、`/skills` で確認します。例として `$system-development:project-manager` を選択してください。共通資料の参照はインストール先のスキルパスを基準にします。開発対象にある従来版と併用する場合は、名前空間と版を確認してください。従来版の削除は自動では行いません。

## 導入先との境界

導入先の AGENTS.md はこの配布物に含めません。スキルの認識に追記は不要です。配布元と利用版は上記の一覧の marketplaceSource と version で確認できます。共通手順は各スキルから [共通作業契約](plugins/system-development/skills/_shared/work-contract.md) を参照します。毎回のスキル使用を指示する場合やプロジェクト固有の起動・検証手順を指定する場合は、導入先で管理します。導入だけで全依頼への適用が強制されるわけではありません。旧版のパスを指定している場合は、移行時に実際のスキルパスを基準とした参照に見直してください。

検査にはGitとPython 3が必要です。[検査手順](plugins/system-development/skills/_shared/impact-check.md)のCI例は任意です。フックやコンテナ設定の追加、外部サービスの設定変更は行いません。

更新前には新しい配布版と変更点を確認してください。配布元の一覧更新後も、インストール済みの版を別途確認します。削除する場合は `codex plugin remove system-development@development-skills` を実行し、他に利用するプラグインがない場合だけ `codex plugin marketplace remove development-skills` を実行します。
