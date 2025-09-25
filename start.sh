#!/bin/bash

echo "========================================"
echo "在庫管理システム - 起動中 (v2.0)"
echo "カテゴリー管理機能付き"
echo "========================================"
echo

if [ ! -d "venv" ]; then
    echo "エラー: 仮想環境が見つかりません。"
    echo "先に ./setup.sh を実行してください。"
    exit 1
fi

echo "仮想環境をアクティベート中..."
source venv/bin/activate

echo
echo "アプリケーションを起動中..."
echo "ブラウザで http://localhost:5001 にアクセスしてください"
echo
echo "停止するには Ctrl+C を押してください"
echo

python src/main.py

echo
echo "アプリケーションが停止しました。"

