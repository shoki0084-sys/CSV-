## グラフ作成ツールの使い方

このフォルダにある `main.py` は、CSVファイルからデータを読み込み、

- 円グラフ
- 棒グラフ
- ヒストグラム

を作成し、PNG画像として保存する簡単なツールです。

### 事前準備

1. Python をインストールしておきます（3.9〜3.12 を推奨）。
2. コマンドプロンプト（または PowerShell）で、このフォルダに移動します。
3. 必要なライブラリをインストールします。

```bash
pip install -r requirements.txt
```

### 使い方

1. Google ドライブのリンク（`https://drive.google.com/file/d/1Ph7tXTQsn556B5hjZ946fGIfc_rdAWGA/view?usp=sharing`）からCSVファイルを自分のPCにダウンロードします。
2. ダウンロードしたCSVファイルを、このフォルダに置き、ファイル名を確認します（例：`data.csv`）。
3. `main.py` 内の「設定」部分で、次を自分のCSVに合わせて変更します。
   - `csv_path`：CSVファイル名
   - `category_column`：円グラフ・棒グラフで使う列名（カテゴリ列）
   - `value_column`：円グラフ・棒グラフで使う値の列名（数値列）
   - `hist_column`：ヒストグラムで使う数値列名
4. コマンドプロンプト（または PowerShell）で次を実行します。

```bash
python main.py
```

### 出力

スクリプトを実行すると、同じフォルダに以下の3つの画像ファイルが作成されます。

- `pie_chart.png`
- `bar_chart.png`
- `histogram.png`

それぞれ、円グラフ・棒グラフ・ヒストグラムの画像です。



