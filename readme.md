- 👋 Hi, I’m @Matt Okikura
- 👀 I’m interested in Machine Vision coding with C/C++, python, Java, C# and flutter/Dart.
- 🌱 I’m currently learning IoT with alognics device API for Deep learning and IoT equipment.
- 💞️ I’m looking to collaborate on image processing projects.
- 📫 How to reach me is to access my profile is you want!

## Daily market YouTube script generator

`market_report.py` assembles a 15分のマーケット台本テンプレート。毎朝5時(JST)に最新のRSSニュース(Reuters/DailyChartbook/Jeff Hirsch)を収集し、結論・導入・チャート解説・重要ニュース4本・気になる銘柄・モメンタム銘柄を並べた原稿を生成します。さらに note 用の約20行サマリー記事も同時に書き出せるようにしました。Gemini/Gemini Studioのスケジュール実行やGoogle Drive保存での自動化を想定しています。

### 使い方

```bash
pip install -r requirements.txt
python market_report.py --output script.txt \
  --spotlight-us SPY QQQ \
  --spotlight-jp 7203.T 9984.T \
  --momentum-us NVDA MSFT AMZN META \
  --momentum-jp 8035.T 6861.T 6501.T 5401.T \
  --note-output note_summary.txt
```

- `--max-news` で見出し数(デフォルト4)を調整できます。
- `--conclusion` や `--intro` を渡せば結論/導入を差し替えられます。
- `--output` を省略すると標準出力に印刷されます。
- `--note-output` にファイルパスを指定すると note 用の約20行サマリー記事を別ファイルに保存します。

### note向け20行サマリーの構成

1. 見出しと収録日時
2. 概要と相場トーン
3. 重要ニュース4本 (RSSから最新順)
4. 注目チャート(米/日)
5. モメンタム銘柄(米/日)
6. マクロ/センチメント/イベント/コモディティ/為替/ポジション/季節性メモ
7. 短期・中期スタンスと結び

### Gemini / Gemini Studio からの実行手順

1. **Gemini APIキーを用意**し、環境変数 `GEMINI_API_KEY` に設定。Google Cloud で Secret Manager を使う場合は Cloud Run/Functions にシークレットをマウント。
2. **コンテナ化**: `python:3.11-slim` ベースで `requirements.txt` をインストールし、`market_report.py` をエントリーポイントにした Docker イメージを作成 (例は `Dockerfile` を新規で用意)。
3. **Gemini Studio プロジェクト作成**: Studio で新規エージェントを作り、ツールとして「外部HTTP呼び出し」か「Cloud Run呼び出し」を追加。スケジュールを JST 05:00 に設定。
4. **実行命令プロンプト例 (System/Instruction)**:
   - 「毎朝5時JSTに `market_report.py --output /tmp/script.txt --note-output /tmp/note.txt` を実行し、結果をGoogle Driveの指定フォルダに保存。失敗時はログを通知」
   - 「引数 `--spotlight-us`/`--spotlight-jp`/`--momentum-us`/`--momentum-jp` は当日朝に更新されたティッカーリストを使用」
5. **Google Drive 連携**: 実行後に `/tmp/script.txt` と `/tmp/note.txt` を Drive API でアップロードし、Gemini のバッチ処理やカスタムワークフローに渡す。
6. **検証**: `python -m compileall .` や `python market_report.py --output /tmp/script.txt --note-output /tmp/note.txt` でローカル確認。

### スケジューリング例(Google系ワークフローの想定)

1. Cloud Scheduler で「毎日 05:00 JST」に Cloud Functions/Cloud Run を起動。
2. コンテナ内で `market_report.py --output /tmp/script.txt --note-output /tmp/note.txt` を実行。
3. 生成した `/tmp/script.txt` と `/tmp/note.txt` を Google Drive へアップロードし、Gemini/Gemini Studio のバッチ処理に渡す。

<!---
Matt-Masahide/Matt-Masahide is a ✨ special ✨ repository because its `README.md` (this file) appears on your GitHub profile.
You can click the Preview link to take a look at your changes.
--->
