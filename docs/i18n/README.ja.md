# WebExtract Studio 1.0.0 · 日本語

[English](../../README.md) · [LICENSE](../../LICENSE) · [AI](../../ai_plugins/README.md)

## 許可を得たページからのデータ抽出

ペルシア語の画面で静的 HTML の表や一覧から行を選び、項目を確認して Excel、CSV、JSONL に出力します。SQLite がページ単位で進捗を保存し、重複を除きます。予約実行はアプリの起動中のみ有効です。

## インストールと試用

**1.** 信頼できるリポジトリからソースをダウンロードして展開し、プロジェクト直下で Python 3.11 の仮想環境を作成します。

```sh
python -m venv .venv
```

**2.** Linux / macOS: `source .venv/bin/activate` · Windows PowerShell: `.\.venv\Scripts\Activate.ps1`

環境を有効にして指定バージョンの依存パッケージとブラウザーを導入します。初回はインターネット接続が必要です。出力先には未作成のフォルダーを指定します。

```sh
python -m pip install -r requirements.lock
python -m pip install --no-build-isolation --no-deps -e .
python -m playwright install chromium
python -m webextract demo --out runs/sample
```

**3.** ローカルのデモでは重複を除いた 3 件が出力されます。最初のコマンドは画面を開きます。次のコマンドは中断した処理を同じ設定と出力先で再開する場合のみ使用します。

```sh
python -m webextract.gui
python -m webextract run project.json --out runs/job --resume
```

アクセス制限と robots の規則を守ってください。バックアップは暗号化されません。外部モデルへの送信には明示的な許可が必要です。Windows の受け入れ試験は未完了です。

> [!WARNING]
> ⚠️ **免責事項と商用利用条件:**
> 本プロジェクトは教育・学術・研究のみを目的とする独立した個人の取り組みです。商用利用、工業的複製、営利システムへの導入には、原発行者および原資料の所有者による事前の明示的な書面での許可が必要です。研究目的外の使用や無断での商用展開について、開発者は責任を負いません。
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
