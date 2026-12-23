# デスクトップアプリへのインストール

Claude デスクトップアプリの Chat と Cowork で、このリポジトリのスキルを使えるようにする手順。claude.ai（Web）でも同じ操作になる。Claude Code（ターミナルと、デスクトップアプリの Code タブ）で使う場合は、[Claude Code へのインストール](install-claude-code.md)に従う。

マーケットプレイスは、プラグインの一覧を載せた Git リポジトリを指す。プラグインは、スキルをまとめて配布する単位を指す。マーケットプレイス `na9amura-skills` を一度追加し、使うプラグインを選んで入れる。

| プラグイン | 使う場面 | 入るスキル |
| --- | --- | --- |
| `doc-writing` | 技術文書や企画・設計文書を書く | `tech-doc-writing`、`product-spec-drafting` |
| `writing-skill-eval` | 文章を書くスキルの変更を評価する | `writing-skill-eval` |

## 必要なもの

- Claude のアカウント。プラグインは全プランで使える
- Team・Enterprise プランでは、マーケットプレイスの追加が組織の設定で許可されていること。許可されていないと、追加が拒否される

このリポジトリは公開されているので、GitHub アカウントとの接続は要らない。

## マーケットプレイスの追加

1. サイドバーの Customize を開く。
2. Plugins を開く。
3. Add を押し、Add marketplace を選ぶ。
4. Add from a repository を選ぶ。
5. `na9amura/skills` を入力し、追加する。

プラグインの一覧に `doc-writing` と `writing-skill-eval` が出れば、追加できている。

## プラグインのインストール

1. Plugins の一覧で `doc-writing` を選ぶ。
2. 内容を確かめ、Add を押す。

スキルの評価もする場合は、`writing-skill-eval` も同じ操作で入れる。

## 動作の確認

1. 新しいチャットを開く。
2. 入力欄に `/` を入力する。
3. `doc-writing` と続けて入力し、候補を絞り込む。

候補に `tech-doc-writing` と `product-spec-drafting` が出れば使える。候補から選ぶほか、「この手順書を直して」のように依頼すると、内容に合うスキルを Claude が読み込む。

## 更新

Customize → Plugins でマーケットプレイス `na9amura-skills` の Check for updates を選ぶと、リポジトリの最新の内容が取り込まれる。Sync automatically をオンにすると、以後は自動で取り込まれる。

## 削除

プラグインを削除する場合は、Customize → Plugins でプラグインを開き、メニューの Remove を選ぶ。使うのを一時的に止めるだけなら、削除せずに Disable plugin で無効にする。

マーケットプレイスごと削除する場合は、`na9amura-skills` のメニューから Remove を選ぶ。

## うまくいかないとき

| 症状 | 対処 |
| --- | --- |
| Add marketplace が出ない、または追加が拒否される | Team・Enterprise プランでは組織の Owner に、マーケットプレイスの追加が許可されているかを確かめる |
| `/` の候補にスキルが出ない | Customize → Plugins でプラグインが有効かを確かめ、新しいチャットを開く |
| Cowork で使えない | 新しいタスクを始める。追加したプラグインは、次に始めるタスクから読み込まれる |

## 参考

- [Plugins（Claude 公式ドキュメント）](https://claude.com/docs/plugins/overview)
- [Use plugins in Claude（Claude ヘルプセンター）](https://support.claude.com/en/articles/13837440-use-plugins-in-claude-cowork)
