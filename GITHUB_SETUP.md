# GitHubへのアップロード手順（CSVファイルディレクトリ）

現在、`CSVファイル`ディレクトリ内でGitリポジトリが初期化され、3つのファイルがコミットされています。

## 現在の状態

✅ Gitリポジトリ初期化済み
✅ ファイルをコミット済み（3ファイル：original_data.csv, score_analyzer.py, score_results.csv）
❌ リモートリポジトリ未設定（GitHubにまだアップロードされていません）

## GitHubにアップロードする手順

### ステップ1: GitHubでリポジトリを作成

1. https://github.com にログイン
2. 右上の「+」ボタンをクリック → 「New repository」を選択
3. リポジトリ名を入力（例: `csv-score-analyzer`）
4. 説明を入力（オプション）
5. **「Initialize this repository with a README」のチェックを外す**（既にファイルがあるため）
6. 「Create repository」をクリック

### ステップ2: リモートリポジトリを追加

PowerShellで`CSVファイル`ディレクトリにいる状態で、以下を実行：

```powershell
git remote add origin https://github.com/あなたのユーザー名/リポジトリ名.git
```

**例：**
```powershell
git remote add origin https://github.com/username/csv-score-analyzer.git
```

### ステップ3: ブランチ名を確認（必要に応じて変更）

現在のブランチ名を確認：
```powershell
git branch
```

GitHubでは通常`main`ブランチを使用しますが、現在は`master`です。
必要に応じて変更：
```powershell
git branch -M main
```

### ステップ4: GitHubにプッシュ

ブランチが`master`の場合：
```powershell
git push -u origin master
```

ブランチが`main`の場合：
```powershell
git push -u origin main
```

### 完了！

これで、GitHubでリポジトリを確認できるようになります。

## トラブルシューティング

### 認証エラーが発生する場合

GitHubへのプッシュ時に認証が必要な場合：

1. **Personal Access Token (PAT) を使用する**
   - GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
   - 新しいトークンを生成（`repo`権限を付与）
   - プッシュ時にパスワードの代わりにトークンを入力

2. **GitHub CLIを使用**
   ```powershell
   gh auth login
   gh repo create csv-score-analyzer --public --source=. --remote=origin --push
   ```

### リモートを間違って追加してしまった場合

削除して再追加：
```powershell
git remote remove origin
git remote add origin https://github.com/あなたのユーザー名/正しいリポジトリ名.git
```


