# Codexプラグインの導入

配布元は `codex-development-harness`、プラグインは `codex-development-harness`。配布用リポジトリのルートにある README の手順で、承認された版を導入する。13スキルと同階層の `_shared/` は一式で使う。個別のコピーは不要。

導入後は Codex のスキル一覧で名前と参照パスを確認する。スキルの選択には `codex-development-harness:` を付ける。共通規則は [共通作業契約](work-contract.md)、検査は [影響判定と証拠の検査](impact-check.md) を参照する。検査には対象リポジトリの Git と Python 3 を使う。

プロジェクトの AGENTS.md は導入先で管理する。プラグインは作成・上書きしない。配置情報の記載は不要。スキルを修正する場合は配布元でレビューし、導入済みのキャッシュを直接変更しない。
