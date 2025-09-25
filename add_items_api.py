#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Excel品目データをAPI経由で追加するスクリプト
"""

import pandas as pd
import random
import requests
import time
import json

def add_items_via_api():
    """ExcelファイルからAPIエンドポイント経由で品目を追加"""
    excel_path = r'C:\Users\User03\Documents\品目.xlsx'
    api_base = 'http://127.0.0.1:5001/api'

    try:
        # Excelファイルを読み取り
        print(f"[INFO] Excelファイルを読み取り中: {excel_path}")
        df = pd.read_excel(excel_path)

        # 最初のカラムを使用
        target_column = df.columns[0]

        print(f"[INFO] カラム: {df.columns.tolist()}")
        print(f"[INFO] 対象カラム: {target_column}")
        print(f"[INFO] 総行数: {len(df)}")

        # 現在の品目数を取得して、次の品目コードを決定
        items_response = requests.get(f'{api_base}/items?per_page=1', timeout=5)
        if items_response.status_code == 200:
            total_items = items_response.json().get('pagination', {}).get('total', 0)
            next_item_code = total_items + 1
        else:
            next_item_code = 1

        print(f"[INFO] 次の品目コードは {next_item_code:04d} から開始します")

        added_count = 0
        skipped_count = 0

        for index, row in df.iterrows():
            # 品目名を取得
            item_name = str(row[target_column]).strip()

            if not item_name or item_name == 'nan':
                skipped_count += 1
                continue

            # ランダム値を生成
            unit_price = random.randint(100, 10000)
            manufacturer = random.choice(['メーカーA', 'メーカーB', 'メーカーC', 'メーカーD'])
            supplier = random.choice(['サプライヤー1', 'サプライヤー2', 'サプライヤー3'])

            # API経由で品目を追加
            item_data = {
                'item_name': item_name,
                'unit': '個',
                'unit_price': unit_price,
                'category': 'その他',
                'manufacturer': manufacturer,
                'supplier': supplier
            }

            try:
                response = requests.post(
                    f'{api_base}/items',
                    json=item_data,
                    timeout=10
                )

                if response.status_code == 200:
                    result = response.json()
                    if result.get('success'):
                        added_count += 1
                        print(f"[ADD] {item_name} (¥{unit_price})")
                    else:
                        skipped_count += 1
                        print(f"[SKIP] {item_name}: {result.get('message', 'Unknown error')}")
                else:
                    skipped_count += 1
                    print(f"[ERROR] {item_name}: HTTP {response.status_code}")

            except requests.exceptions.RequestException as e:
                print(f"[ERROR] APIリクエストエラー: {str(e)}")
                skipped_count += 1

            # API負荷軽減のため少し待機
            if added_count % 10 == 0:
                time.sleep(0.1)

            # 進捗表示
            if (added_count + skipped_count) % 50 == 0:
                print(f"[INFO] 処理済み: {added_count + skipped_count} / {len(df)}")

        print(f"\n[OK] 正常に {added_count} 件の品目を追加しました。")
        print(f"[INFO] スキップした件数: {skipped_count} 件")

    except Exception as e:
        print(f"[ERROR] エラー: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("[INFO] アプリケーションが起動していることを確認してください")
    print("[INFO] http://127.0.0.1:5001 で在庫管理システムが動作している必要があります")
    print()

    # ヘルスチェック
    try:
        response = requests.get('http://127.0.0.1:5001/api/health', timeout=5)
        if response.status_code == 200:
            print("[OK] アプリケーションが正常に動作しています")
            add_items_via_api()
        else:
            print("[ERROR] アプリケーションが正常に応答していません")
    except requests.exceptions.RequestException:
        print("[ERROR] アプリケーションに接続できません。先にアプリを起動してください。")
        print("起動コマンド: python src/main.py")