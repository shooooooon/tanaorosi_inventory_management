#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Excelファイルから品目データを読み取り、品目マスターに追加するスクリプト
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

def generate_item_code():
    """新しい品目コードを生成"""
    # 既存の最大品目コードを取得
    last_item = Item.query.order_by(Item.item_code.desc()).first()
    if last_item and last_item.item_code.isdigit():
        next_code = int(last_item.item_code) + 1
    else:
        next_code = 1
    return f"{next_code:04d}"

def add_excel_items():
    """Excelファイルから品目を読み取り、データベースに追加"""
    excel_path = r'C:\Users\User03\Documents\品目.xlsx'
    app = create_app()

    try:
        # Excelファイルを読み取り
        print(f"Excelファイルを読み取り中: {excel_path}")
        df = pd.read_excel(excel_path)

        print(f"読み取ったデータ:")
        print(df.head())
        print(f"カラム: {df.columns.tolist()}")
        print(f"行数: {len(df)}")

        with app.app_context():
            added_count = 0

            for index, row in df.iterrows():
                # 品目名を取得（複数の可能性のあるカラム名を試す）
                item_name = None
                for col in ['品目名', '商品名', 'item_name', 'name', '名前', '防火対象物']:
                    if col in df.columns and pd.notna(row[col]):
                        item_name = str(row[col]).strip()
                        if item_name:  # 空文字列ではない場合のみ
                            break

                if not item_name:
                    print(f"行 {index + 1}: 品目名が見つかりません。スキップします。")
                    continue

                # 既存の品目名をチェック
                existing_item = Item.query.filter_by(item_name=item_name).first()
                if existing_item:
                    print(f"品目 '{item_name}' は既に存在します。スキップします。")
                    continue

                # ランダム値を生成
                random_values = generate_random_values()

                # 新しい品目を作成
                new_item = Item(
                    item_code=generate_item_code(),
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

                print(f"追加: {new_item.item_code} - {item_name} (¥{random_values['unit_price']})")

            # データベースにコミット
            db.session.commit()
            print(f"\n[OK] 正常に {added_count} 件の品目を追加しました。")

    except FileNotFoundError:
        print(f"[ERROR] Excelファイルが見つかりません: {excel_path}")
    except Exception as e:
        print(f"[ERROR] エラー: {str(e)}")
        if 'db' in locals():
            db.session.rollback()

if __name__ == "__main__":
    add_excel_items()