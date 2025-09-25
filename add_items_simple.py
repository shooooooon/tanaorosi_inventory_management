#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Excelファイルから品目データを読み取り、品目マスターに追加するスクリプト（修正版）
"""

import pandas as pd
import random
import sys
import os
from datetime import datetime

# プロジェクトのsrcディレクトリをパスに追加
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from models.inventory import db, Item
from main import create_app

def generate_random_values():
    """ランダムな数値を生成"""
    return {
        'unit_price': random.randint(100, 10000),
        'manufacturer': random.choice(['メーカーA', 'メーカーB', 'メーカーC', 'メーカーD']),
        'supplier': random.choice(['サプライヤー1', 'サプライヤー2', 'サプライヤー3'])
    }

def add_items_from_excel():
    """Excelファイルから品目を読み取り、データベースに追加"""
    excel_path = r'C:\Users\User03\Documents\品目.xlsx'
    app = create_app()

    try:
        # Excelファイルを読み取り
        print(f"[INFO] Excelファイルを読み取り中: {excel_path}")
        df = pd.read_excel(excel_path)

        # カラム名は「防火対象物」
        target_column = '防火対象物'

        print(f"[INFO] カラム: {df.columns.tolist()}")
        print(f"[INFO] 総行数: {len(df)}")

        with app.app_context():
            # 既存の最大品目コードを取得
            last_item = Item.query.order_by(Item.item_code.desc()).first()
            if last_item and last_item.item_code.isdigit():
                next_code = int(last_item.item_code) + 1
            else:
                next_code = 1

            added_count = 0
            skipped_count = 0

            for index, row in df.iterrows():
                # 品目名を取得
                item_name = str(row[target_column]).strip()

                if not item_name or item_name == 'nan':
                    skipped_count += 1
                    continue

                # 既存の品目名をチェック
                existing_item = Item.query.filter_by(item_name=item_name).first()
                if existing_item:
                    print(f"[SKIP] 品目 '{item_name}' は既に存在します。")
                    skipped_count += 1
                    continue

                # ランダム値を生成
                random_values = generate_random_values()

                # 新しい品目を作成
                new_item = Item(
                    item_code=f"{next_code:04d}",
                    item_name=item_name,
                    unit='個',  # デフォルト単位
                    unit_price=random_values['unit_price'],
                    category='その他',  # 指定されたカテゴリ
                    manufacturer=random_values['manufacturer'],
                    supplier=random_values['supplier'],
                    created_at=datetime.now(),
                    updated_at=datetime.now()
                )

                db.session.add(new_item)
                added_count += 1
                next_code += 1

                print(f"[ADD] {new_item.item_code} - {item_name} (¥{random_values['unit_price']})")

                # 100件ごとにコミット
                if added_count % 100 == 0:
                    db.session.commit()
                    print(f"[INFO] {added_count} 件処理完了...")

            # 最終コミット
            db.session.commit()
            print(f"\n[OK] 正常に {added_count} 件の品目を追加しました。")
            print(f"[INFO] スキップした件数: {skipped_count} 件")

    except Exception as e:
        print(f"[ERROR] エラー: {str(e)}")
        if 'db' in locals():
            db.session.rollback()
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    add_items_from_excel()