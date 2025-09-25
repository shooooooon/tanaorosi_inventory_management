@echo off
echo ========================================
echo 在庫管理システム - セットアップ (v2.0)
echo カテゴリー管理機能付き
echo ========================================
echo.

echo Python バージョンを確認中...
python --version
if %errorlevel% neq 0 (
    echo エラー: Python が見つかりません。
    echo Python 3.8以上をインストールしてください。
    echo https://www.python.org/downloads/
    pause
    exit /b 1
)

echo.
echo 仮想環境を作成中...
python -m venv venv
if %errorlevel% neq 0 (
    echo エラー: 仮想環境の作成に失敗しました。
    pause
    exit /b 1
)

echo.
echo 仮想環境をアクティベート中...
call venv\Scripts\activate

echo.
echo 依存パッケージをインストール中...
pip install --upgrade pip
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo エラー: パッケージのインストールに失敗しました。
    pause
    exit /b 1
)

echo.
echo データベースを初期化中...
python src\init_data.py
if %errorlevel% neq 0 (
    echo エラー: データベースの初期化に失敗しました。
    pause
    exit /b 1
)

echo.
echo ========================================
echo セットアップが完了しました！
echo ========================================
echo.
echo 次の手順:
echo 1. start.bat をダブルクリックしてアプリケーションを起動
echo 2. ブラウザで http://localhost:5001 にアクセス
echo.
echo 新機能:
echo - カテゴリー管理機能
echo - リアルタイム検索
echo - 印刷最適化
echo.
pause

