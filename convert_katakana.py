#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
半角カタカナを全角カタカナに一括変換するスクリプト
"""

import sqlite3
import unicodedata
import sys
from datetime import datetime

def normalize_katakana(text):
    """半角カタカナを全角カタカナに変換"""
    if not text:
        return text

    # unicodedataのNFKC正規化で半角カタカナ→全角カタカナ変換
    normalized = unicodedata.normalize('NFKC', text)
    return normalized

def main():
    """メイン処理"""
    db_path = 'instance/database/app.db'

    try:
        # データベース接続
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        print("=== 半角カタカナ→全角カタカナ変換スクリプト ===")
        print(f"データベース: {db_path}")
        print(f"実行時刻: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()

        # 変換対象の品目を取得
        cursor.execute('SELECT id, item_code, item_name, manufacturer, supplier FROM items')
        items = cursor.fetchall()

        converted_count = 0
        changes = []

        for item_id, item_code, item_name, manufacturer, supplier in items:
            # 各フィールドを変換
            new_item_name = normalize_katakana(item_name) if item_name else item_name
            new_manufacturer = normalize_katakana(manufacturer) if manufacturer else manufacturer
            new_supplier = normalize_katakana(supplier) if supplier else supplier

            # 変更があった場合のみ更新
            if (new_item_name != item_name or
                new_manufacturer != manufacturer or
                new_supplier != supplier):

                changes.append({
                    'id': item_id,
                    'code': item_code,
                    'old_name': item_name,
                    'new_name': new_item_name,
                    'old_manufacturer': manufacturer,
                    'new_manufacturer': new_manufacturer,
                    'old_supplier': supplier,
                    'new_supplier': new_supplier
                })
                converted_count += 1

        if converted_count == 0:
            print("変換対象の品目がありませんでした。")
            return

        print(f"変換対象品目: {converted_count}件")
        print()
        print("=== 変更内容プレビュー ===")
        for i, change in enumerate(changes[:5]):  # 最初の5件を表示
            print(f"{i+1}. {change['code']}")
            if change['old_name'] != change['new_name']:
                print(f"   品目名: '{change['old_name']}' → '{change['new_name']}'")
            if change['old_manufacturer'] != change['new_manufacturer']:
                print(f"   メーカー: '{change['old_manufacturer']}' → '{change['new_manufacturer']}'")
            if change['old_supplier'] != change['new_supplier']:
                print(f"   仕入先: '{change['old_supplier']}' → '{change['new_supplier']}'")
            print()

        if len(changes) > 5:
            print(f"... 他 {len(changes) - 5} 件")

        print()
        response = input("この変更を実行しますか？ (y/N): ")

        if response.lower() in ['y', 'yes']:
            print("\n変換を実行中...")

            # 更新実行
            for change in changes:
                cursor.execute('''
                    UPDATE items
                    SET item_name = ?, manufacturer = ?, supplier = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (change['new_name'], change['new_manufacturer'], change['new_supplier'], change['id']))

            conn.commit()
            print(f"[完了] {converted_count}件の品目を変換しました。")

            # バックアップ情報を表示
            print()
            print("[ログ] 変更ログ:")
            with open(f'katakana_conversion_log_{datetime.now().strftime("%Y%m%d_%H%M%S")}.txt', 'w', encoding='utf-8') as f:
                f.write(f"半角カタカナ→全角カタカナ変換ログ\n")
                f.write(f"実行日時: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"変換件数: {converted_count}件\n\n")

                for change in changes:
                    f.write(f"品目コード: {change['code']}\n")
                    if change['old_name'] != change['new_name']:
                        f.write(f"  品目名: '{change['old_name']}' → '{change['new_name']}'\n")
                    if change['old_manufacturer'] != change['new_manufacturer']:
                        f.write(f"  メーカー: '{change['old_manufacturer']}' → '{change['new_manufacturer']}'\n")
                    if change['old_supplier'] != change['new_supplier']:
                        f.write(f"  仕入先: '{change['old_supplier']}' → '{change['new_supplier']}'\n")
                    f.write("\n")

            print(f"変更ログファイルを作成しました: katakana_conversion_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")

        else:
            print("変換をキャンセルしました。")

    except sqlite3.Error as e:
        print(f"[エラー] データベースエラー: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"[エラー] エラーが発生しました: {e}")
        sys.exit(1)
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    main()