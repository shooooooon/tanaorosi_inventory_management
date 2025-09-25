#!/bin/bash

echo "========================================"
echo "在庫管理システム - セットアップ (v2.0)"
echo "カテゴリー管理機能付き"
echo "========================================"
echo

# Pythonバージョンチェック
echo "Python バージョンを確認中..."
if ! command -v python3 &> /dev/null; then
    echo "エラー: Python3 が見つかりません。"
    echo "Python 3.8以上をインストールしてください。"
    exit 1
fi

python3 --version

echo
echo "仮想環境を作成中..."
python3 -m venv venv
if [ $? -ne 0 ]; then
    echo "エラー: 仮想環境の作成に失敗しました。"
    exit 1
fi

echo
echo "仮想環境をアクティベート中..."
source venv/bin/activate

echo
echo "依存パッケージをインストール中..."
pip install --upgrade pip
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "エラー: パッケージのインストールに失敗しました。"
    exit 1
fi

echo
echo "データベースを初期化中..."
python src/init_data.py
if [ $? -ne 0 ]; then
    echo "エラー: データベースの初期化に失敗しました。"
    exit 1
fi

echo
echo "========================================"
echo "セットアップが完了しました！"
echo "========================================"
echo
echo "次の手順:"
echo "1. ./start.sh を実行してアプリケーションを起動"
echo "2. ブラウザで http://localhost:5001 にアクセス"
echo
echo "新機能:"
echo "- カテゴリー管理機能"
echo "- リアルタイム検索"
echo "- 印刷最適化"
echo

