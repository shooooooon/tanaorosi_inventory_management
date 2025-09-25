#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Excelファイルからデータを読み込んで在庫管理データベースに投入するスクリプト
"""

import pandas as pd
import sqlite3
from datetime import datetime
import os
import sys

def read_excel_file(file_path):
    """Excelファイルを読み込む"""
    try:
        # .xls形式の場合はxlrdエンジンを使用
        if file_path.endswith('.xls'):
            df = pd.read_excel(file_path, engine='xlrd')
        else:
            df = pd.read_excel(file_path)
        
        print(f"Excelファイルを読み込みました: {file_path}")
        print(f"行数: {len(df)}, 列数: {len(df.columns)}")
        print(f"カラム名: {list(df.columns)}")
        
        return df
    except Exception as e:
        print(f"Excelファイルの読み込みでエラーが発生しました: {e}")
        return None

def analyze_excel_structure(df):
    """Excelファイルの構造を分析する"""
    print("\n=== Excelファイル構造分析 ===")
    print("最初の5行:")
    print(df.head())
    print("\nデータ型:")
    print(df.dtypes)
    print("\n欠損値:")
    print(df.isnull().sum())

def connect_to_database():
    """データベースに接続"""
    try:
        db_path = os.path.join('instance', 'inventory.db')
        conn = sqlite3.connect(db_path)
        return conn
    except Exception as e:
        print(f"データベース接続エラー: {e}")
        return None

def get_existing_items(conn):
    """既存の品目コードを取得"""
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT item_code FROM items")
        existing_codes = [row[0] for row in cursor.fetchall()]
        return set(existing_codes)
    except Exception as e:
        print(f"既存データ取得エラー: {e}")
        return set()

def import_excel_to_database(df, conn):
    """ExcelデータをSQLiteデータベースに投入"""
    cursor = conn.cursor()
    existing_codes = get_existing_items(conn)
    
    imported_count = 0
    skipped_count = 0
    
    current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    print("\n=== データベース投入開始 ===")
    
    for index, row in df.iterrows():
        try:
            # データの自動マッピング（列名から推測）
            item_code = None
            item_name = None
            category = "その他"
            unit = "個"
            unit_price = 0.0
            
            # 列名から適切な値を推測してマッピング
            for col in df.columns:
                col_lower = str(col).lower()
                if any(keyword in col_lower for keyword in ['code', 'コード', '品目コード', '商品コード']):
                    item_code = str(row[col]) if pd.notna(row[col]) else f"ITEM_{index+1:03d}"
                elif any(keyword in col_lower for keyword in ['name', '名前', '品名', '商品名', '項目']):
                    item_name = str(row[col]) if pd.notna(row[col]) else f"商品_{index+1}"
                elif any(keyword in col_lower for keyword in ['category', 'カテゴリ', '分類', '部門']):
                    category = str(row[col]) if pd.notna(row[col]) else "その他"
                elif any(keyword in col_lower for keyword in ['unit', '単位']):
                    unit = str(row[col]) if pd.notna(row[col]) else "個"
                elif any(keyword in col_lower for keyword in ['price', '単価', '価格']):
                    try:
                        unit_price = float(row[col]) if pd.notna(row[col]) else 0.0
                    except:
                        unit_price = 0.0
            
            # デフォルト値の設定
            if not item_code:
                item_code = f"ITEM_{index+1:03d}"
            if not item_name:
                # 最初に見つかる文字列データを品名として使用
                for col in df.columns:
                    if pd.notna(row[col]) and isinstance(row[col], str) and len(str(row[col]).strip()) > 0:
                        item_name = str(row[col])
                        break
                if not item_name:
                    item_name = f"商品_{index+1}"
            
            # 既存のアイテムコードをチェック
            if item_code in existing_codes:
                print(f"スキップ: {item_code} は既に存在します")
                skipped_count += 1
                continue
            
            # データベースに挿入
            cursor.execute("""
                INSERT INTO items (
                    item_code, item_name, unit, unit_price, category,
                    manufacturer, supplier, alert_quantity,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                item_code, item_name, unit, unit_price, category,
                "メーカー未設定", "仕入先未設定", 0.0,
                current_time, current_time
            ))
            
            existing_codes.add(item_code)
            imported_count += 1
            
            if imported_count % 10 == 0:
                print(f"処理済み: {imported_count}件")
                
        except Exception as e:
            print(f"行 {index+1} の処理でエラー: {e}")
            continue
    
    # コミット
    conn.commit()
    
    print(f"\n=== インポート完了 ===")
    print(f"インポート件数: {imported_count}")
    print(f"スキップ件数: {skipped_count}")
    
    return imported_count

def main():
    """メイン処理"""
    excel_file = r"C:\Users\User03\Desktop\棚卸表・項目253用.xls"
    
    if not os.path.exists(excel_file):
        print(f"Excelファイルが見つかりません: {excel_file}")
        return
    
    # Excelファイルを読み込み
    df = read_excel_file(excel_file)
    if df is None:
        return
    
    # データ構造を分析
    analyze_excel_structure(df)
    
    # データベースに接続
    conn = connect_to_database()
    if conn is None:
        return
    
    try:
        # データをインポート
        imported_count = import_excel_to_database(df, conn)
        
        if imported_count > 0:
            print(f"\n✅ {imported_count}件のデータを正常にインポートしました")
        else:
            print("\n⚠️ インポートされたデータはありません")
            
    finally:
        conn.close()

if __name__ == "__main__":
    main()