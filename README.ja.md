<p align="center">
  <img src="docs/banner.png" alt="CleanYourMail — ノイズを取り除いた受信トレイ" width="100%">
</p>

<p align="center">
  <a href="https://github.com/jparedesDS/cleanyourmail-app/actions/workflows/tests.yml"><img src="https://github.com/jparedesDS/cleanyourmail-app/actions/workflows/tests.yml/badge.svg" alt="tests"></a>
  <img src="https://img.shields.io/badge/license-MIT-b9f36a?labelColor=08110d" alt="MIT">
  <img src="https://img.shields.io/badge/python-3.12%2B-b9f36a?labelColor=08110d" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/windows-10%2F11%20x64-b9f36a?labelColor=08110d" alt="Windows 10/11 x64">
  <img src="https://img.shields.io/badge/local--by--default-opt%20in%20feedback-b9f36a?labelColor=08110d" alt="デフォルトでローカル、フィードバックは任意">
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.pt-BR.md">Português (BR)</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.it.md">Italiano</a> ·
  <b>日本語</b> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.zh-TW.md">繁體中文</a> ·
  <a href="README.ko.md">한국어</a>
</p>

# CleanYourMail アプリ

**ノイズを取り除いた受信トレイを、ネイティブ Windows アプリで。** CleanYourMail アプリは、[CleanYourMail](https://github.com/jparedesDS/cleanyourmail) CLI の PySide6 フロントエンドです。メールボックスの接続、片付ける対象の選択、元に戻せるプランの確認、取り消しまでをガイドします。

ブラウザなし、ローカルサーバーなし、アカウントなし、テレメトリーなし、本文へのアクセスなし、完全削除なし。アプリ自身が接続するのは、公開 GitHub リリースフィード（更新用）とフィードバック Worker（送信を押して同意した場合のみ）だけです。

> **ステータス:** `0.7.0` は現在の Windows 向け Early MVP リリースです。固定された CleanYourMail CLI `2.0.1` をサイドカーとして同梱し、365 日の制限なしで受信トレイ全体をスキャンして、送信者の多い上位 5 件ずつのバッチで処理します。自動アップデートは引き続き利用できます。インストール済みのアプリが公開 GitHub リリースを確認し、インストーラーの SHA-256 を検証して、1 回の確認後にインストールします。Gmail は動作し、Outlook.com と Hotmail は Microsoft Graph 経由で動作し、Microsoft 365 は条件付きです。[プロバイダーの状態](#provider-status)を参照してください。

## ダウンロード

[Windows 10/11 x64 用 CleanYourMail アプリ 0.7.0](https://github.com/jparedesDS/cleanyourmail-app/releases/latest) は、固定された CleanYourMail CLI `2.0.1` をサイドカーとして同梱するユーザー単位のインストーラーで、管理者権限は不要です。

0.7.0 のインストーラーはコード署名されていません。初回起動時に Windows SmartScreen が「不明な発行元」の警告を表示することがあります。**詳細情報** を選び、次に **実行** を選んでから、リリースで公開されている SHA-256 を `CleanYourMail-Setup-0.7.0.exe` と照合してください:

```powershell
Get-FileHash .\CleanYourMail-Setup-0.7.0.exe -Algorithm SHA256
```

リリースでは `HASH  filename` 形式の `.sha256` ファイルも公開されています。

## 自動アップデート

インストール済みのアプリは、[公開 GitHub リリース](https://github.com/jparedesDS/cleanyourmail-app/releases/latest)を最大 6 時間に 1 回確認します。ヘッダーの **Updates** ボタンを使えばいつでも確認できます。このリクエストはアプリのバージョンと IP アドレスを GitHub に伝えますが、アカウント、メールボックス、トークンのデータは送りません。

新しいバージョンがあると、バナーに **Install update** と **Later** が表示されます。**Install update** で一度確認します。その後、正確な `CleanYourMail-Setup-<version>.exe` と公開された `.sha256` を HTTPS でダウンロードし、何かを実行する前に SHA-256 を検証してからアプリを終了し、インストーラーを現在のユーザー向けにサイレントで実行して新しいバージョンを起動します。

失敗した更新がループしたり、アプリの実行中にインストールされたりすることはありません。自動チェックが失敗した場合は何も表示されないため、**Updates** を押して手動で確認できます。手動チェックが失敗すると、ローカライズされたメッセージと **Open GitHub** が表示されます。リリースに有効なインストーラーまたはチェックサムがない場合、バナーは **Install update** の代わりに **Open GitHub** を表示します。ダウンロード、検証、ハッシュが失敗すると、ローカライズされたエラーとともに **Install update** で再試行でき、**Open GitHub** でリリースページを開けます。更新ヘルパーを開始できない場合、アプリは開いたままでバナーに **Open GitHub** が表示されます。インストーラーが開始後に失敗した場合、ヘルパーが以前のアプリを再度開きます。保存された失敗バナーはないため、**Updates** で再試行するか、リリースページを手動で開いてください。

0.7.0 のインストーラーはコード署名されていないため、手動で実行するときと同様、更新時に SmartScreen が警告することがあります。**詳細情報** を選び、**実行** を選んでください。SHA-256 はダウンロードの完全性を示すもので、公開元を証明するものではありません。コード署名が次のセキュリティ対策です。自動インストールが使えない場合（ソースから実行している場合など）、同じ流れでリリースページを案内し、手動でインストールできます。

Gmail はアプリパスワードと 2 段階認証で動作します。Outlook.com と Hotmail は Microsoft サインイン（Microsoft Graph）で動作します。Microsoft 365 の職場または学校アカウントは、組織が許可している場合に動作することがあります。許可されていない場合、アプリは IT 管理者に転送できるメッセージを表示します。macOS と Linux は 0.7.0 の対象外です。

## このアプリが必要な理由

CleanYourMail CLI はエンジンであり、唯一の正となる情報源です。IMAP アクセス、分類、プラン、元に戻せる移動、取り消しジャーナルはすでに CLI が担っています。足りないのは、ターミナルを使いたくない人、TOML ファイルを編集したくない人のための短い道筋です。

このアプリは、エンジンを複製せずにその道筋を追加します:

- プロバイダーを選び、設定を手書きせずに接続できます。
- チェックボックスとラジオボタンでカテゴリとモードを選べます。
- 何かが変わる前に、スキャンしてレポートを読み、プランを確認できます。
- 明示的なレビューの後にだけ適用し、同じウィンドウから取り消せます。
- すべての画面を英語またはスペイン語で読めます。

アプリ自身が IMAP、プランニング、移動、取り消し、配信停止を実装することはありません。固定された CleanYourMail CLI サイドカーを呼び出して結果を表示するため、安全モデルもルールも 1 つに保たれます。

## スクリーンショット

<p align="center">
  <img src="docs/images/app-provider.png" alt="プロバイダーを選び、メールボックスアドレスを入力" width="49%">
  <img src="docs/images/app-review.png" alt="適用前にプランを確認" width="49%">
</p>

<p align="center"><em>合成デモデータです。プロバイダーを選び、適用する前にプランを確認してください。</em></p>

## 要件

- インストーラーは Windows 10/11 x64 向けです。
- ソースから実行する場合のみ Python **3.12+** が必要です。
- CleanYourMail CLI `2.0.1` のサイドカー。インストーラーには同梱されています。開発時は、同じ JSON 契約を持つビルド済みの `cym-cli.exe` を `CYM_CLI` に指定してください。アプリが `mail.py` を直接実行することはありません。

## 開発

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[dev]"
python -m cleanyourmail_app --version
```

`python -m cleanyourmail_app --version` は `CleanYourMail app 0.7.0` を出力します。

テストを実行:

```bash
python -m pytest -q
```

スイートはダミーの CLI フィクスチャを使います。実際のメールボックス、認証情報、ネットワークアクセスは必要ありません。

## アプリの機能

1. **ようこそ / プロバイダー。** Gmail、Outlook / Microsoft 365、Yahoo、iCloud、Fastmail、Proton Bridge、カスタム IMAP から選び、メールアドレスを入力します。
2. **接続。** Gmail はアプリパスワードのガイド付きフロー、Outlook.com・Hotmail・Microsoft 365 は Microsoft サインイン（Graph）、その他はプロバイダー別のアプリパスワードのヘルプを用意しています。通常のパスワードを求められることはありません。
3. **設定。** 片付けるカテゴリ、フォルダーかアーカイブか、保護、上限、言語。既定の上限は CLI 2.0 に従い、移動 500 件、グループごとに 200 件です。フォルダー名はアプリの言語に合わせます。
4. **バッチごとの確認と整理。** 1 バッチは送信者の多い上位 5 件です。送信者ごとの表で、何が移動し、何が残り、その理由を確認できます。1 回の確認後にバッチ全体が適用されます。スキャンは受信トレイ全体が対象です。
5. **チェック。** フォルダーを見てから、続行するかそのバッチを取り消します。**次のバッチへ進む**と、手順 4 と 5 を残りがなくなるまで繰り返します。
6. **配信停止。** 確認済みの各バッチの後に提案されます。まずドライランを行い、配信停止は取り消せないことを警告します。送信は任意で、事前に確認されます。**いいえ、結構です**を選ぶとスキップします。手動リンクはテキストとして表示されるだけです。Outlook（Graph）ではメールによる配信停止は無効です。
7. **完了。** 新着メール用のルール：Gmail の XML エクスポート、または Sieve ファイル（Fastmail、Proton、カスタム）。Outlook、Yahoo、iCloud には手動の手順を案内します。締めくくりではバッチごとに取り消しの 1 行を表示し、アプリパスワードまたは Microsoft のアクセスを削除するよう促します。

アプリを再び起動すると、CLI の `status --json` をもとに適切なステップから再開します。CLI のエラーは、英語またはスペイン語のわかりやすいメッセージで表示されます。Microsoft 365 では、同意がブロックされた場合、アプリ ID 付きで IT 部門に転送するためのメッセージを表示します。

## フィードバック

フィードバックは **オプトインで手動** です。アプリのヘッダーにある **フィードバック** ボタン、または[ウェブサイトのフォーム](https://cleanyourmail.org/#feedback)から開けます。バックグラウンドでフィードバックデータが収集されることはなく、**送信** を押して同意行に同意するまで、フォームは何も送信しません。自動で行われるネットワークリクエストは、上で説明したアップデート確認だけです。

- アプリは、アプリとサイドカーのバージョン、Windows のバージョン、プロバイダー名、フォルダー／アーカイブのモード、選択したカテゴリ、言語を **編集可能なチェックリスト** に事前入力します。
- 共有したくないものは編集または削除してください。パスワード、トークン、メールアドレス、メールの件名、メッセージ ID、ファイルパスをメッセージやチェックリストに **含めないでください**。
- 任意の連絡先フィールドは、Discord のハンドル、GitHub ユーザー名、メールアドレスを残せる唯一の場所です。必須ではありません。
- リクエストは Cloudflare Worker（`cleanyourmail-feedback`）に送られ、検証されたうえで非公開の Discord チャンネルに転送されます。Discord の webhook は Cloudflare のシークレットであり、アプリやウェブサイトに同梱されることはありません。
- **アカウント、テレメトリー、分析、クラッシュレポートはありません。** Worker はメッセージ本文を保存せず、短時間のソルト付き IP レート制限を適用します。

<a id="provider-status"></a>

## プロバイダーの状態

| プロバイダー | アプリでの経路 | 状態 |
|---|---|---|
| Gmail | アプリパスワード + 2FA | 合格、CLI 2.0.1 で検証済み |
| Outlook.com / Hotmail | Microsoft サインイン（Graph） | 動作。メールによる配信停止は無効 |
| Microsoft 365 | Microsoft サインイン（Graph） | 条件付き：組織が許可している場合に動作することがある。実環境では未検証 |
| Yahoo、iCloud | アプリパスワード | 文書化済み、実環境では未検証 |
| Fastmail | アプリパスワード | 文書化済み、スモークテスト未実施 |
| Proton Bridge | Bridge パスワード | 文書化済み、スモークテスト未実施 |
| カスタム IMAP | ホスト。TLS 付きの固定ポート 993 | 文書化済み、スモークテスト未実施 |

アプリはこれらの状態を正直に示します。Microsoft 365、Yahoo、iCloud が検証済みであるとはうたいません。

## セキュリティモデル

- **オプトインのフィードバック以外はローカル優先。** アカウント、クラウド、テレメトリー、本文へのアクセスはありません。アプリ自身のリクエストは 2 つだけです。GitHub の公開リリース確認（バージョンと IP のみ、最大 6 時間に 1 回または **Updates** を押したとき）と、送信を押して同意した後のフィードバック POST です。メールのネットワークアクセスはサイドカーが担います。
- **更新は検証済み。** インストーラーは GitHub リリースから HTTPS でダウンロードし、公開された SHA-256 で検証し、1 回の確認後にのみ実行します。0.7.0 のインストーラーはコード署名されていないため SmartScreen が警告することがあります。SHA-256 は整合性を示すもので、発行元を証明するものではありません。
- **CLI のみ。** アプリは CLI にない機能を追加できません。
- **argv にシークレットを置かない。** アプリパスワードは CLI の `password_file` に書き込まれ、コマンドライン引数として渡されることはありません。
- **アプリ設定にシークレットを保存しない。** シークレットが QSettings、ログ、エラーダイアログ、テスト出力に入ることはありません。
- **まずレビュー。** レビュー済みのプランなしに書き込みません。取り消しは常にワンクリックです。
- **完全削除なし。** 移動とアーカイブは元に戻せます。
- **配信停止は任意で、確認が必要です。** 確認済みのバッチの後、アプリはまずドライランを行い、取り消せないことを警告します。確認するまで何も送信されず、**いいえ、結構です**を選ぶとスキップします。
- **英語とスペイン語を同等にサポート。** すべての文字列は `i18n/*.json` にあります。

脆弱性の報告方法は [SECURITY.md](SECURITY.md) を参照してください。

## プロジェクト構成

| パス | 内容 |
|---|---|
| `src/cleanyourmail_app/` | ネイティブアプリのパッケージ。 |
| `src/cleanyourmail_app/version.py` | アプリバージョンの唯一の情報源。 |
| `src/cleanyourmail_app/__main__.py` | `python -m cleanyourmail_app` のエントリーポイント。 |
| `src/cleanyourmail_app/app.py` | ローカルサービスを構築し、ウィザードを開きます。 |
| `src/cleanyourmail_app/ui/` | PySide6 のウィンドウ、ページ、ウィジェット、テーマ、リソース。 |
| `src/cleanyourmail_app/domain/` | プロバイダーカタログ、設定、ユーザー設定、プランモデル。 |
| `src/cleanyourmail_app/services/` | サイドカークライアント（`cli.py`）、構成（`config.py`）、シークレット（`secrets.py`）、OAuth（`oauth.py`）、設定（`settings.py`）。 |
| `src/cleanyourmail_app/i18n/` | 英語とスペイン語の文字列。 |
| `scripts/` | サイドカーとアプリのビルド、インストーラーのスモークテスト。 |
| `packaging/` | Inno Setup スクリプトとアイコン。 |
| `tests/` | ダミーの CLI フィクスチャを使う pytest と pytest-qt のスイート。 |
| `docs/superpowers/specs/` | 設計ドキュメント（アプリ 0.3.0、フィードバック 0.4.0）。 |
| `docs/superpowers/plans/` | タスクごとの実装計画。 |

## リンク

- アプリのリリース: <https://github.com/jparedesDS/cleanyourmail-app/releases/latest>
- Skill と CLI: <https://github.com/jparedesDS/cleanyourmail>
- ウェブサイト: <https://cleanyourmail.org/>
- 安全モデル: <https://github.com/jparedesDS/cleanyourmail/blob/master/docs/SAFETY.md>

## ❤️ サポート

このプロジェクトが役に立ったら、Ko-fi または Buy Me a Coffee で活動を支援できます ☕

<a href="https://ko-fi.com/jparedesds" target="_blank"><img src="https://storage.ko-fi.com/cdn/kofi2.png?v=6" alt="Support me on Ko-fi" width="222"/></a> <a href="https://buymeacoffee.com/jparedesds" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" width="200"/></a>

## ライセンス

MIT。[LICENSE](LICENSE) を参照してください。

---

<div align="center">
  <sub>Built and maintained by <a href="https://jparedesds.com/">jparedesDS.com</a> · <a href="https://huggingface.co/jparedesDS">Hugging Face</a> · <a href="https://github.com/jparedesDS">GitHub</a></sub>
</div>
