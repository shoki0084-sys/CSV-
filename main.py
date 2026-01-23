import pandas as pd
import matplotlib.pyplot as plt


def input_date() -> str:
    """
    日付を入力して
    """
    date_str = input("日付を入力してください (例: 2024-06-18): ")
    return date_str
- ヒストグラム      
を作成して画面に表示します。

下の「設定」部分を、ご自身の CSV に合わせて変更してください。
"""

# ======== 設定（ここを書き換えてください）========
# CSVファイルのパス（同じフォルダにある場合はファイル名だけでOK）
csv_path = "score_results.csv"  # 例: "score_results.csv"

    # 円グラフ・棒グラフで使う「所属」列
    belong_column = "所属"          # CSV内の「所属」列名   

    # ヒストグラムで使う数値列（例: テストの点数など）
    score_column = "点数"           # CSV内の数値列名
    # ==============================================

    # CSVを読み込み
    df = pd.read_csv(csv_path)

    # 必要な列が存在するかチェック
    for col in [belong_column, score_column]:
        if col not in df.columns:
            raise ValueError(f"CSVに列 '{col}' が見つかりません。現在の列: {list(df.columns)}")

    # 「所属」ごとの人数カウント
    counts = df[belong_column].value_counts().sort_index()
    labels = counts.index
    values = counts.values
    total = values.sum()

    # 円グラフの各セクションに「割合（%）」と「人数」を表示するフォーマッタ
    def make_autopct(vals):
        def _autopct(pct: float) -> str:
            absolute = int(round(pct * total / 100.0))
            return f"{pct:.1f}%\n({absolute}人)"

        return _autopct

    # ===== 円グラフ（所属ごとの参加者割合）=====
    plt.figure(figsize=(6, 6))
    plt.pie(
        values,
        labels=labels,
        autopct=make_autopct(values),
        startangle=90,
        counterclock=False,
    )
    plt.title("所属ごとの参加者割合")
    plt.tight_layout()
    plt.show()

    # ===== 棒グラフ（所属ごとの平均点・最高点・最低点）=====
    # 所属ごとに点数の平均・最高・最低を集計
    stats = df.groupby(belong_column)[score_column].agg(["mean", "max", "min"]).sort_index()

    x = range(len(stats))
    width = 0.25  # 棒の太さ（3系列のため少し細め）

    plt.figure(figsize=(10, 6))
    plt.bar([i - width for i in x], stats["mean"], width=width, label="平均点")
    plt.bar(x, stats["max"], width=width, label="最高点")
    plt.bar([i + width for i in x], stats["min"], width=width, label="最低点")

    plt.xlabel("所属")
    plt.ylabel("スコア")
    plt.title("所属ごとのスコア統計（平均・最高・最低）")
    plt.xticks(x, stats.index, rotation=45, ha="right")
    plt.legend()
    plt.tight_layout()
    plt.show()

    # ===== ヒストグラム（全参加者のスコア分布）=====
    scores = df[score_column].dropna()

    # ビン数をデータ数から自動計算（最低5、最大20）
    n = len(scores)
    bins = max(5, min(20, int(n ** 0.5))) if n > 0 else 10

    plt.figure(figsize=(8, 5))
    plt.hist(scores, bins=bins, edgecolor="black")
    plt.xlabel(score_column)
    plt.ylabel("人数")
    plt.title("全参加者のスコア分布（ヒストグラム）")
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()


