#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sqlite3
import random
from datetime import datetime

# ダミーデータ定義
CATEGORIES = [
    "食品・飲料",
    "日用品",
    "文房具",
    "電子機器",
    "衣料品",
    "書籍・雑誌",
    "スポーツ用品",
    "家庭用品"
]

DUMMY_ITEMS = [
    # 食品・飲料
    {"code": "FOOD001", "name": "コーヒー豆（ブラジル産）", "unit": "kg", "price": 1200, "category": "食品・飲料", "manufacturer": "カフェ・ブラジル", "supplier": "輸入商事"},
    {"code": "FOOD002", "name": "緑茶（静岡産）", "unit": "袋", "price": 800, "category": "食品・飲料", "manufacturer": "茶園", "supplier": "お茶の里"},
    {"code": "FOOD003", "name": "クッキー詰合せ", "unit": "箱", "price": 1500, "category": "食品・飲料", "manufacturer": "スイートベーカリー", "supplier": "菓子卸"},
    {"code": "FOOD004", "name": "ミネラルウォーター", "unit": "本", "price": 100, "category": "食品・飲料", "manufacturer": "クリアウォーター", "supplier": "飲料卸"},
    {"code": "FOOD005", "name": "オリーブオイル", "unit": "本", "price": 2000, "category": "食品・飲料", "manufacturer": "メディテラニアン", "supplier": "輸入食品"},

    # 日用品
    {"code": "DAILY001", "name": "ハンドソープ", "unit": "本", "price": 300, "category": "日用品", "manufacturer": "クリーンケア", "supplier": "日用品卸"},
    {"code": "DAILY002", "name": "トイレットペーパー", "unit": "パック", "price": 600, "category": "日用品", "manufacturer": "ソフトペーパー", "supplier": "紙製品卸"},
    {"code": "DAILY003", "name": "洗濯洗剤", "unit": "本", "price": 400, "category": "日用品", "manufacturer": "洗剤メーカー", "supplier": "家庭用品卸"},
    {"code": "DAILY004", "name": "歯ブラシセット", "unit": "セット", "price": 500, "category": "日用品", "manufacturer": "オーラルケア", "supplier": "衛生用品卸"},
    {"code": "DAILY005", "name": "ティッシュペーパー", "unit": "箱", "price": 200, "category": "日用品", "manufacturer": "ソフトティッシュ", "supplier": "紙製品卸"},

    # 文房具
    {"code": "STAT001", "name": "ボールペン（黒）", "unit": "本", "price": 150, "category": "文房具", "manufacturer": "ペンテック", "supplier": "文具卸"},
    {"code": "STAT002", "name": "ノート（A4）", "unit": "冊", "price": 300, "category": "文房具", "manufacturer": "ペーパープロダクツ", "supplier": "文具卸"},
    {"code": "STAT003", "name": "クリアファイル", "unit": "枚", "price": 100, "category": "文房具", "manufacturer": "オフィスサプライ", "supplier": "文具卸"},
    {"code": "STAT004", "name": "修正テープ", "unit": "本", "price": 250, "category": "文房具", "manufacturer": "コレクト", "supplier": "文具卸"},
    {"code": "STAT005", "name": "付箋セット", "unit": "セット", "price": 400, "category": "文房具", "manufacturer": "メモテック", "supplier": "文具卸"},

    # 電子機器
    {"code": "ELEC001", "name": "USBケーブル（Type-C）", "unit": "本", "price": 800, "category": "電子機器", "manufacturer": "ケーブルテック", "supplier": "電子部品卸"},
    {"code": "ELEC002", "name": "モバイルバッテリー", "unit": "個", "price": 3000, "category": "電子機器", "manufacturer": "パワーソース", "supplier": "電子機器卸"},
    {"code": "ELEC003", "name": "ワイヤレスマウス", "unit": "個", "price": 2500, "category": "電子機器", "manufacturer": "コンピューターアクセサリー", "supplier": "PC周辺機器卸"},
    {"code": "ELEC004", "name": "Bluetoothスピーカー", "unit": "個", "price": 5000, "category": "電子機器", "manufacturer": "サウンドテック", "supplier": "音響機器卸"},
    {"code": "ELEC005", "name": "スマートフォンケース", "unit": "個", "price": 1500, "category": "電子機器", "manufacturer": "プロテクトケース", "supplier": "モバイルアクセサリー卸"},

    # 衣料品
    {"code": "CLOTH001", "name": "Tシャツ（Mサイズ）", "unit": "枚", "price": 1200, "category": "衣料品", "manufacturer": "カジュアルウェア", "supplier": "衣料品卸"},
    {"code": "CLOTH002", "name": "ジーンズ（Lサイズ）", "unit": "本", "price": 4000, "category": "衣料品", "manufacturer": "デニムブランド", "supplier": "衣料品卸"},
    {"code": "CLOTH003", "name": "靴下セット", "unit": "セット", "price": 800, "category": "衣料品", "manufacturer": "ソックスメーカー", "supplier": "衣料品卸"},
    {"code": "CLOTH004", "name": "帽子（キャップ）", "unit": "個", "price": 2000, "category": "衣料品", "manufacturer": "ハットカンパニー", "supplier": "帽子卸"},
    {"code": "CLOTH005", "name": "スニーカー", "unit": "足", "price": 8000, "category": "衣料品", "manufacturer": "フットウェア", "supplier": "靴卸"},

    # 書籍・雑誌
    {"code": "BOOK001", "name": "ビジネス書「成功の法則」", "unit": "冊", "price": 1800, "category": "書籍・雑誌", "manufacturer": "ビジネス出版", "supplier": "書籍卸"},
    {"code": "BOOK002", "name": "料理雑誌", "unit": "冊", "price": 600, "category": "書籍・雑誌", "manufacturer": "料理出版社", "supplier": "雑誌卸"},
    {"code": "BOOK003", "name": "小説「夏の物語」", "unit": "冊", "price": 1400, "category": "書籍・雑誌", "manufacturer": "文学出版", "supplier": "書籍卸"},
    {"code": "BOOK004", "name": "技術書「プログラミング入門」", "unit": "冊", "price": 3200, "category": "書籍・雑誌", "manufacturer": "技術出版社", "supplier": "専門書卸"},
    {"code": "BOOK005", "name": "趣味雑誌「アウトドア」", "unit": "冊", "price": 800, "category": "書籍・雑誌", "manufacturer": "趣味出版", "supplier": "雑誌卸"},

    # スポーツ用品
    {"code": "SPORT001", "name": "サッカーボール", "unit": "個", "price": 3000, "category": "スポーツ用品", "manufacturer": "スポーツテック", "supplier": "スポーツ用品卸"},
    {"code": "SPORT002", "name": "ランニングシューズ", "unit": "足", "price": 12000, "category": "スポーツ用品", "manufacturer": "ランナーズ", "supplier": "スポーツ靴卸"},
    {"code": "SPORT003", "name": "ヨガマット", "unit": "枚", "price": 2500, "category": "スポーツ用品", "manufacturer": "フィットネス", "supplier": "スポーツ用品卸"},
    {"code": "SPORT004", "name": "水筒（スポーツ用）", "unit": "本", "price": 1800, "category": "スポーツ用品", "manufacturer": "ハイドロボトル", "supplier": "スポーツ用品卸"},
    {"code": "SPORT005", "name": "タオルセット", "unit": "セット", "price": 1500, "category": "スポーツ用品", "manufacturer": "スポーツタオル", "supplier": "繊維製品卸"},

    # 家庭用品
    {"code": "HOME001", "name": "掃除機（コードレス）", "unit": "台", "price": 25000, "category": "家庭用品", "manufacturer": "クリーンテック", "supplier": "家電卸"},
    {"code": "HOME002", "name": "電気ケトル", "unit": "台", "price": 6000, "category": "家庭用品", "manufacturer": "キッチンアプライ", "supplier": "家電卸"},
    {"code": "HOME003", "name": "収納ボックス", "unit": "個", "price": 1200, "category": "家庭用品", "manufacturer": "ストレージ", "supplier": "収納用品卸"},
    {"code": "HOME004", "name": "LED電球（60W相当）", "unit": "個", "price": 800, "category": "家庭用品", "manufacturer": "ライトテック", "supplier": "電材卸"},
    {"code": "HOME005", "name": "キッチンタイマー", "unit": "個", "price": 1000, "category": "家庭用品", "manufacturer": "タイムキーパー", "supplier": "キッチン用品卸"}
]

def create_dummy_data():
    """既存データを削除してダミーデータを投入"""
    try:
        # データベース接続
        conn = sqlite3.connect('instance/database/app.db')
        cursor = conn.cursor()

        print("既存データを削除中...")
        # 外部キー制約を一時的に無効化
        cursor.execute("PRAGMA foreign_keys = OFF")

        # 既存データを削除
        cursor.execute("DELETE FROM inventory_records")
        cursor.execute("DELETE FROM inventory_summaries")
        cursor.execute("DELETE FROM items")
        cursor.execute("DELETE FROM system_configs")

        print(f"{len(DUMMY_ITEMS)}件のダミー品目データを投入中...")

        # ダミーデータを投入
        current_time = datetime.now()

        for i, item in enumerate(DUMMY_ITEMS, 1):
            cursor.execute("""
                INSERT INTO items (
                    item_code, item_name, unit, unit_price, category,
                    manufacturer, supplier, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                item['code'], item['name'], item['unit'], item['price'],
                item['category'], item['manufacturer'], item['supplier'],
                current_time, current_time
            ))

        # 外部キー制約を再有効化
        cursor.execute("PRAGMA foreign_keys = ON")

        # 変更をコミット
        conn.commit()

        # 投入結果を確認
        cursor.execute("SELECT COUNT(*) FROM items")
        item_count = cursor.fetchone()[0]

        cursor.execute("SELECT DISTINCT category FROM items ORDER BY category")
        categories = [row[0] for row in cursor.fetchall()]

        print(f"✅ ダミーデータ投入完了:")
        print(f"   品目数: {item_count}件")
        print(f"   カテゴリー数: {len(categories)}個")
        print(f"   カテゴリー: {', '.join(categories)}")

        conn.close()
        return True

    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("ダミーデータ投入スクリプト")
    print("=" * 50)

    success = create_dummy_data()

    if success:
        print("\n🎉 ダミーデータの投入が完了しました!")
        print("アプリケーションをリロードしてください。")
    else:
        print("\n❌ ダミーデータの投入に失敗しました。")