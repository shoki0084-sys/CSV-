"""
参加者のスコアデータを読み込み、各参加者の平均、最高点、最低点を算出するプログラム
Googleドライブの共有リンクから直接データを読み込むことができます
"""

import pandas as pd
import os
import sys
import re
import requests
import tempfile

def download_from_google_drive(share_url):
    """
    Googleドライブの共有リンクからファイルIDを抽出し、ダウンロードURLを生成
    
    Args:
        share_url (str): Googleドライブの共有リンク
    
    Returns:
        str: ダウンロード用のURL
    """
    # ファイルIDを抽出
    file_id_match = re.search(r'/d/([a-zA-Z0-9_-]+)', share_url)
    if file_id_match:
        file_id = file_id_match.group(1)
        # ダウンロード用URLを生成
        download_url = f"https://drive.google.com/uc?export=download&id={file_id}"
        return download_url, file_id
    return None, None


def load_data_from_source(source):
    """
    ローカルファイルまたはGoogleドライブのURLからデータを読み込む
    
    Args:
        source (str): ファイルパスまたはGoogleドライブのURL
    
    Returns:
        pandas.DataFrame: 読み込んだデータ
    """
    # GoogleドライブのURLかどうかを判定
    if 'drive.google.com' in source:
        print("Googleドライブからデータをダウンロード中...")
        download_url, file_id = download_from_google_drive(source)
        
        if not download_url:
            print("エラー: GoogleドライブのURLからファイルIDを抽出できませんでした。")
            return None
        
        try:
            # ファイルをダウンロード
            response = requests.get(download_url, stream=True)
            response.raise_for_status()
            
            # ファイル形式を判定（Content-Typeから、またはURLから推測）
            content_type = response.headers.get('Content-Type', '')
            
            # 一時ファイルに保存してから読み込む
            with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp_file:
                tmp_file.write(response.content)
                tmp_path = tmp_file.name
            
            # ファイル形式を判定して読み込み
            try:
                # まずExcelとして試す
                df = pd.read_excel(tmp_path)
                file_type = "Excel"
            except:
                try:
                    # CSVとして試す
                    df = pd.read_csv(tmp_path, encoding='utf-8')
                    file_type = "CSV"
                except:
                    try:
                        df = pd.read_csv(tmp_path, encoding='shift_jis')
                        file_type = "CSV (Shift-JIS)"
                    except:
                        df = pd.read_csv(tmp_path, encoding='cp932')
                        file_type = "CSV (CP932)"
            
            # 一時ファイルを削除
            os.unlink(tmp_path)
            
            print(f"Googleドライブから{file_type}ファイルをダウンロードしました。")
            return df
            
        except Exception as e:
            print(f"Googleドライブからのダウンロード中にエラーが発生しました: {e}")
            return None
    else:
        # ローカルファイルとして読み込み
        file_ext = os.path.splitext(source)[1].lower()
        
        if file_ext == '.csv':
            try:
                df = pd.read_csv(source, encoding='utf-8')
            except UnicodeDecodeError:
                try:
                    df = pd.read_csv(source, encoding='shift_jis')
                except:
                    df = pd.read_csv(source, encoding='cp932')
        elif file_ext in ['.xlsx', '.xls']:
            df = pd.read_excel(source)
        else:
            print(f"エラー: サポートされていないファイル形式です: {file_ext}")
            return None
        
        return df


def analyze_scores(file_path_or_url):
    """
    ファイルからデータを読み込み、各参加者のスコア統計を計算
    
    Args:
        file_path_or_url (str): データファイルのパス（CSVまたはExcel）またはGoogleドライブのURL
    
    Returns:
        tuple: (各参加者の統計情報を含むDataFrame, 元のデータのDataFrame)
    """
    try:
        # データを読み込む
        df = load_data_from_source(file_path_or_url)
        
        if df is None:
            return None, None
        
        print(f"データを読み込みました")
        print(f"データ形状: {df.shape[0]}行 × {df.shape[1]}列\n")
        print("データの最初の5行:")
        print(df.head())
        print("\n")
        
        # 参加者名の列を特定（最初の列を参加者名と仮定）
        participant_col = df.columns[0]
        
        # 数値列を特定（スコア列を探す）
        # 一般的にスコアは数値列に含まれる
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        
        if len(numeric_cols) == 0:
            print("エラー: 数値データが見つかりませんでした。")
            return None, None
        
        # 参加者ごとにグループ化してスコアを集計
        participants_data = {}
        
        for idx, row in df.iterrows():
            participant = str(row[participant_col])
            # すべての数値列からスコアを取得
            scores = [row[col] for col in numeric_cols if pd.notna(row[col])]
            
            if len(scores) > 0:
                if participant not in participants_data:
                    participants_data[participant] = []
                # 各スコアを参加者のリストに追加
                participants_data[participant].extend(scores)
        
        # 各参加者の統計を計算
        results = []
        
        for participant, all_scores in participants_data.items():
            if len(all_scores) > 0:
                avg_score = sum(all_scores) / len(all_scores)
                max_score = max(all_scores)
                min_score = min(all_scores)
                
                results.append({
                    '参加者名': participant,
                    '平均点': round(avg_score, 2),
                    '最高点': int(max_score),
                    '最低点': int(min_score),
                    'スコア数': len(all_scores),
                    '合計点': sum(all_scores)
                })
        
        # 結果をDataFrameに変換
        result_df = pd.DataFrame(results)
        
        # 平均点で降順ソート
        if not result_df.empty:
            result_df = result_df.sort_values('平均点', ascending=False).reset_index(drop=True)
            # 順位を追加
            result_df.insert(0, '順位', range(1, len(result_df) + 1))
        
        return result_df, df
        
    except Exception as e:
        print(f"エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        return None, None


def print_formatted_results(result_df):
    """
    結果を見やすい形式で表示する
    
    Args:
        result_df (pandas.DataFrame): 分析結果のDataFrame
    """
    if result_df is None or result_df.empty:
        return
    
    # 列幅を設定
    col_widths = {
        '順位': 6,
        '参加者名': 20,
        '平均点': 10,
        '最高点': 8,
        '最低点': 8,
        'スコア数': 8,
        '合計点': 8
    }
    
    # ヘッダーを表示
    header = "+" + "-" * (col_widths.get('順位', 6) - 1)
    for col in result_df.columns:
        if col != '順位':
            header += "+" + "-" * (col_widths.get(col, 12) - 1)
    header += "+"
    print(header)
    
    # ヘッダー行
    header_row = "|"
    for col in result_df.columns:
        width = col_widths.get(col, 12)
        header_row += f" {col:^{width-2}} |"
    print(header_row)
    
    # セパレーター
    separator = "+" + "-" * (col_widths.get('順位', 6) - 1)
    for col in result_df.columns:
        if col != '順位':
            separator += "+" + "-" * (col_widths.get(col, 12) - 1)
    separator += "+"
    print(separator)
    
    # データ行
    for _, row in result_df.iterrows():
        data_row = "|"
        for col in result_df.columns:
            width = col_widths.get(col, 12)
            value = row[col]
            if isinstance(value, float):
                data_row += f" {value:>{width-2}.2f} |"
            else:
                data_row += f" {str(value):>{width-2}} |"
        print(data_row)
    
    # フッター
    footer = "+" + "-" * (col_widths.get('順位', 6) - 1)
    for col in result_df.columns:
        if col != '順位':
            footer += "+" + "-" * (col_widths.get(col, 12) - 1)
    footer += "+"
    print(footer)


def main():
    """メイン処理"""
    print("=" * 70)
    print(" " * 20 + "参加者スコア分析プログラム")
    print("=" * 70 + "\n")
    
    # デフォルトのGoogleドライブURL
    default_url = "https://drive.google.com/file/d/1yW2zSBQuwf4ZK9vxef6GBZvEtIfPhNvO/view?usp=sharing"
    
    # ファイルパスまたはURLの入力
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        # デフォルトURLを自動的に使用
        print(f"デフォルトのGoogleドライブURLを使用します。")
        print(f"URL: {default_url}\n")
        file_path = default_url
    
    # ファイルパスからクォートを削除
    file_path = file_path.strip('"').strip("'")
    
    # データ分析を実行
    result_df, original_df = analyze_scores(file_path)
    
    if result_df is not None and not result_df.empty:
        # 元のデータをCSVとExcelとして保存
        original_output_csv = "original_data.csv"
        original_df.to_csv(original_output_csv, index=False, encoding='utf-8-sig')
        print(f"[OK] 元のデータを '{original_output_csv}' に保存しました。")
        
        print("\n" + "=" * 70)
        print(" " * 25 + "[ 分析結果 ]")
        print("=" * 70 + "\n")
        
        # 見やすい形式で結果を表示
        print_formatted_results(result_df)
        
        # 結果をCSVファイルに保存
        output_csv = "score_results.csv"
        result_df.to_csv(output_csv, index=False, encoding='utf-8-sig')
        print(f"\n[OK] 結果を '{output_csv}' に保存しました。")
        
        # 結果をExcel形式（スプレッドシート）として保存
        output_excel = "score_analysis.xlsx"
        with pd.ExcelWriter(output_excel, engine='openpyxl') as writer:
            # 分析結果シート
            result_df.to_excel(writer, sheet_name='分析結果', index=False)
            # 元のデータシート
            original_df.to_excel(writer, sheet_name='元のデータ', index=False)
            # 全体統計シートを作成
            stats_data = {
                '統計項目': ['参加者数', '全体平均点', '最高平均点', '最低平均点', '全体最高点', '全体最低点'],
                '値': [
                    len(result_df),
                    round(result_df['平均点'].mean(), 2),
                    round(result_df['平均点'].max(), 2),
                    round(result_df['平均点'].min(), 2),
                    int(result_df['最高点'].max()),
                    int(result_df['最低点'].min())
                ],
                '備考': [
                    '名',
                    '点',
                    f"点 ({result_df.loc[result_df['平均点'].idxmax(), '参加者名']})",
                    f"点 ({result_df.loc[result_df['平均点'].idxmin(), '参加者名']})",
                    '点',
                    '点'
                ]
            }
            stats_df = pd.DataFrame(stats_data)
            stats_df.to_excel(writer, sheet_name='全体統計', index=False)
        
        print(f"[OK] スプレッドシート '{output_excel}' に保存しました。")
        print("      - 分析結果シート: 各参加者の統計情報")
        print("      - 元のデータシート: Googleドライブから取得した元のデータ")
        print("      - 全体統計シート: 全体の統計情報")
        print("=" * 70)
        
        # 全体統計も見やすく表示
        print("\n" + "-" * 70)
        print(" " * 25 + "[ 全体統計 ]")
        print("-" * 70)
        print(f"  - 参加者数     : {len(result_df):>3}名")
        print(f"  - 全体平均点   : {result_df['平均点'].mean():>6.2f}点")
        print(f"  - 最高平均点   : {result_df['平均点'].max():>6.2f}点 ({result_df.loc[result_df['平均点'].idxmax(), '参加者名']})")
        print(f"  - 最低平均点   : {result_df['平均点'].min():>6.2f}点 ({result_df.loc[result_df['平均点'].idxmin(), '参加者名']})")
        print(f"  - 全体最高点   : {result_df['最高点'].max():>3}点")
        print(f"  - 全体最低点   : {result_df['最低点'].min():>3}点")
        print("-" * 70)
        
        # トップ3を表示
        print("\n" + "-" * 70)
        print(" " * 28 + "[ トップ3 ]")
        print("-" * 70)
        top3 = result_df.head(3)
        for idx, (_, row) in enumerate(top3.iterrows(), 1):
            print(f"  {idx}位: {row['参加者名']:20s} - 平均点: {row['平均点']:>5.2f}点 (最高:{row['最高点']:>3}点, 最低:{row['最低点']:>3}点)")
        print("-" * 70)
        
    else:
        print("\n[ERROR] データの分析に失敗しました。")


if __name__ == "__main__":
    main()


if __name__ == "__main__":
    main()

