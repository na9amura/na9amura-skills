# Claude Code へのインストール

Claude Code で、このリポジトリのスキルを使えるようにする手順。デスクトップアプリの Chat と Cowork、claude.ai で使う場合は、[デスクトップアプリへのインストール](install-desktop.md)に従う。

マーケットプレイスは、プラグインの一覧を載せた Git リポジトリを指す。プラグインは、スキルをまとめて配布する単位を指す。マーケットプレイス `na9amura-skills` を一度追加し、使うプラグインを選んで入れる。

| プラグイン | 使う場面 | 入るスキル |
| --- | --- | --- |
| `doc-writing` | 技術文書や企画・設計文書を書く | `tech-doc-writing`、`product-spec-drafting` |
| `writing-skill-eval` | 文章を書くスキルの変更を評価する | `writing-skill-eval` |

## 必要なもの

- Claude Code。`claude --version` で番号が表示されればよい
- `git` コマンド。マーケットプレイスの取得に使う

このリポジトリは公開されているので、GitHub の認証は要らない。

## claude.ai で追加済みの場合

claude.ai かデスクトップアプリで `doc-writing` を追加済みで、ターミナルの Claude Code に同じアカウントでログインしている場合、プラグインは起動時に自動で同期される。`claude plugin list` に `doc-writing@synced` が出ていれば、以降のインストール手順は要らない。同期には Claude Code v2.1.273 以降が要る。

## マーケットプレイスの追加とインストール

コマンドはターミナルで実行する。Claude Code のセッションの中で入力する場合は、手順 1〜3 の `claude plugin` を `/plugin` に置き換える（例：`/plugin install doc-writing@na9amura-skills`）。

1. マーケットプレイスを追加する。

   ```sh
   claude plugin marketplace add na9amura/skills
   ```

   `Successfully added marketplace: na9amura-skills` と表示される。

2. プラグインを入れる。

   ```sh
   claude plugin install doc-writing@na9amura-skills
   ```

   `Successfully installed plugin: doc-writing@na9amura-skills (scope: user)` と表示される。

3. スキルの評価もする場合は、`writing-skill-eval` も入れる。

   ```sh
   claude plugin install writing-skill-eval@na9amura-skills
   ```

4. 開いているセッションがある場合は、そのセッションで `/reload-plugins` を実行する。新しく始めるセッションでは、実行しなくても読み込まれる。

`scope: user` は、同じマシンのすべてのプロジェクトで使える状態を表す。デスクトップアプリの Code タブで開くローカルのセッションでも使える。1 つのリポジトリだけで使う場合は、そのリポジトリに移動し、ターミナルで手順 2 と 3 のコマンドの末尾に `--scope local` を付けて実行する。

クラウドで動くセッション（claude.ai/code など）には、この手順で入れたプラグインは届かない。クラウドで使う場合は、[デスクトップアプリへのインストール](install-desktop.md)の手順でアカウントに追加する。

## 動作の確認

1. `claude plugin list` を実行し、`doc-writing@na9amura-skills` の Status が `enabled` になっていることを確かめる。
2. `claude` でセッションを始める。
3. `/doc-writing` と入力する。

候補に `/doc-writing:tech-doc-writing` と `/doc-writing:product-spec-drafting` が出れば使える。候補から選ぶほか、「この手順書を直して」のように依頼すると、内容に合うスキルを Claude が読み込む。

## 更新

ターミナルで、プラグインごとに更新する。

```sh
claude plugin update doc-writing@na9amura-skills
```

`updated from <旧> to <新>` と表示されたら、Claude Code を起動し直すか、開いているセッションで `/reload-plugins` を実行する。

自動で更新する場合は、セッションで `/plugin` を開き、Marketplaces タブで `na9amura-skills` を選んで自動更新をオンにする。初期設定はオフになっている。

## 削除

ターミナルで、プラグインを削除する。

```sh
claude plugin uninstall doc-writing@na9amura-skills
```

マーケットプレイスごと削除する場合は、次を実行する。このマーケットプレイスから入れたプラグインも同時に削除される。

```sh
claude plugin marketplace remove na9amura-skills
```

## うまくいかないとき

| 症状 | 対処 |
| --- | --- |
| インストール時に `No marketplace by that name has been added` と出る | `claude plugin marketplace add na9amura/skills` を実行してから、もう一度インストールする |
| 開いているセッションの候補にスキルが出ない | `/reload-plugins` を実行する |
| リポジトリに新しい変更があるのに、更新で `already at the latest version` と出る | マーケットプレイスの取得から 30 秒以内は、再取得が省かれる。30 秒以上待ってから、もう一度更新する |

## 参考

- [Install and manage plugins（Claude Code 公式ドキュメント）](https://code.claude.com/docs/en/plugins/install)
