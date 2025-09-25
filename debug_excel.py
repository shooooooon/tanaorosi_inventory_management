#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Excelファイルの詳細内容を確認するスクリプト
"""

import pandas as pd
import numpy as np

def debug_excel():
    """Excelファイルの詳細な内容を確認"""
    excel_path = r'C:\Users\User03\Documents\品目.xlsx'

    try:
        # Excelファイルを読み取り
        print(f"[DEBUG] Excelファイルを読み取り中: {excel_path}")
        df = pd.read_excel(excel_path)

        print(f"\n[INFO] 基本情報:")
        print(f"- 行数: {len(df)}")
        print(f"- 列数: {len(df.columns)}")
        print(f"- カラム: {df.columns.tolist()}")

        print(f"\n[INFO] 最初の10行の詳細:")
        for i in range(min(10, len(df))):
            print(f"行 {i+1}:")
            for col in df.columns:
                val = df.iloc[i][col]
                print(f"  {col}: '{val}' (type: {type(val)}, is_null: {pd.isna(val)})")
            print()

        print(f"\n[INFO] 非空の行を検索:")
        for i, row in df.iterrows():
            has_data = False
            for col in df.columns:
                val = row[col]
                if pd.notna(val) and str(val).strip():
                    has_data = True
                    print(f"行 {i+1}, カラム '{col}': '{val}' (type: {type(val)})")
            if has_data and i >= 20:  # 最初の20行の非空データを表示
                break

        print(f"\n[INFO] ユニークな値の確認:")
        for col in df.columns:
            unique_vals = df[col].dropna().unique()
            print(f"カラム '{col}': {len(unique_vals)} 個のユニーク値")
            if len(unique_vals) <= 10:
                for val in unique_vals[:10]:
                    print(f"  - '{val}'")
            else:
                print(f"  最初の10個:")
                for val in unique_vals[:10]:
                    print(f"  - '{val}'")

    except Exception as e:
        print(f"[ERROR] エラー: {str(e)}")

if __name__ == "__main__":
    debug_excel()