#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
残りの品目データを追加するスクリプト（文字化け回避版）
"""

import requests
import random
import time

def get_remaining_items():
    """まだ追加されていない品目データ"""
    remaining_items = [
        "ＰＥＰ－１０Ｎ",
        "ＭＥＡ１０Ｂ",
        "粉末５０型用ビニールカバー",
        "ＮＬＳＥ－２Ｓ",
        "ＡＬＳ－３",
        "エコベースN",
        "３００１ 温度ヒューズ(72℃) N64F用",
        "３００２ 温度ヒューズ(72℃)",
        "３００２ 温度ヒューズ(120℃)",
        "３００２ 温度ヒューズ(280℃)",
        "３０１０ 温度ヒューズ NS-1用",
        "３０１１ メタル温度ヒューズ(72℃)",
        "３０１２ 温度ヒューズ装置 NS-1セット",
        "３０１４ 温度ヒューズ(72℃)",
        "３０１５ 温度ヒューズ(100℃)",
        "３０１６ 温度ヒューズ(120℃)",
        "３０１７ 温度ヒューズ(150℃)",
        "３０１８ 温度ヒューズ(200℃)",
        "３０１９ 温度ヒューズ(72℃)",
        "３０１９ 温度ヒューズ(160℃)",
        "３０２０ 温度ヒューズ(120℃)",
        "３０２１ 温度ヒューズ(280℃)",
        "３０２２ 棒温度ヒューズ(72℃)",
        "３０２２ 温度ヒューズ(280℃)",
        "３０３０ 温度ヒューズ(72℃)",
        "３０３０ 温度ヒューズ(280℃)",
        "３０３４ 温度ヒューズ装置(HF-1右)",
        "３０３５ 温度ヒューズ装置(HF-1左)",
        "３０３６ 温度ヒューズ(HF-1ヒューズのみ)",
        "３０３８ 温度ヒューズ(72℃)",
        "外付ヒューズ装置Ｎ型",
        "ヒューズホルダーS(72℃)",
        "ヒューズホルダーL(120℃)",
        "ヒューズホルダー(プレート付)",
        "ヒューズホルダーS(72℃)",
        "ヒューズホルダーL(72℃)",
        "ヒューズホルダー(72℃)",
        "ヒューズホルダー(120℃)",
        "ヒューズホルダー(280℃)",
        "ヒューズホルダーL(72℃)",
        "ヒューズホルダーL(ヒューズなし)",
        "ヒューズホルダーLL(ヒューズなし)",
        "３０１４温度ヒューズ(280℃)",
        "ヒューズホルダーL(280℃)",
        "３０３８ 温度ヒューズ(120℃)",
        "3037 温度ヒューズ(280℃)",
        "ＨＫ－３ 加熱試験器(支持棒付)",
        "ＨＫ－３用白金火口",
        "ＨＫ－３用支持棒金具",
        "マノメーター NT-T-3",
        "マノメーター用U字管",
        "マノメーター用切換キー",
        "テストポンプ",
        "シリコンチューブ(10cm)",
        "虫ゴム(30cm)",
        "ダブルノズル(Cノズル)",
        "ピトーゲージ",
        "エポ40A",
        "圧力計 60mm 1/4AT 1.6Mpa",
        "バルブ圧力計 40A",
        "デルター1用メスシリンダー",
        "F92N トルクレンチ(ソケット3ヶ付)",
        "PS-210 検電器",
        "テストハンマー 100g",
        "SG-3 純メタンガス",
        "HF01234Ze ガスボンベ",
        "NKG-2A ガススプレー",
        "TSD400 ガススプレー",
        "FTG-012 加煙試験器(支持棒付)",
        "FTG-012用ジャバラ",
        "FTG-012用ボンベガイド金具",
        "FTG-012用プラスチックノズル",
        "FTG-012用ノズル押え",
        "FTG-012用ノズル落下防止金具",
        "FTGJ001-Z 加煙試験器(支持棒付)",
        "ZEAJ001アダプター",
        "HK-3用ジョイント金具",
        "防火シャッタースケール",
        "新ビートル(2m)",
        "TSD500 ガススプレー",
        "HK-3用燃料タンク(キャップ付)",
        "FZC014脱着器",
        "ベンジン(500mm)",
        "20-S101A(24V0.45Ah)",
        "20-AA600A(24V0.6Ah・小)",
        "4HR-AC-TLB",
        "4N06DA",
        "3HR-CY-SB",
        "20-S103A(24V3.5Ah)",
        "FK859",
        "20-S201A(24V0.225Ah)",
        "3HR-AH-BEB",
        "2H06DA",
        "FK787",
        "FK765",
        "T13E12 3V0.3A",
        "T13E12 6.3V0.15A",
        "T13E12 8V0.15A",
        "T13E12 12V0.11A",
        "T13E12 18V0.11A",
        "T13E12 24V0.11A",
        "T13E12 30V2W",
        "T13E12 35V5W",
        "T13E12 50V5W",
        "T13E12 110V5W",
        "T13E12 120V5W",
        "T13E12 140V5W",
        "T13E12 220V5W",
        "T13E12 250V10W",
        "0102 ガラス管ヒューズ 0.5A",
        "0103 ガラス管ヒューズ 1A",
        "0105 ガラス管ヒューズ 2A",
        "0106 ガラス管ヒューズ 3A",
        "0107 ガラス管ヒューズ 4A",
        "0108 ガラス管ヒューズ 5A",
        "0109 ガラス管ヒューズ 6A",
        "0111 ガラス管ヒューズ 15A",
        "0113 ガラス管ヒューズ 0.1A",
        "ガラス管ヒューズ 25A",
        "ガラス管ヒューズ 6A"
    ]
    return remaining_items

def add_remaining_items():
    """残りの品目をAPI経由で追加"""
    api_base = 'http://127.0.0.1:5001/api'

    items_list = get_remaining_items()

    # 現在の品目数を取得
    try:
        items_response = requests.get(f'{api_base}/items?per_page=1', timeout=5)
        if items_response.status_code == 200:
            total_items = items_response.json().get('pagination', {}).get('total', 0)
            next_item_code = total_items + 1
        else:
            next_item_code = 58
    except:
        next_item_code = 58

    print(f"次の品目コードは {next_item_code:04d} から開始")
    print(f"追加対象: {len(items_list)} 件")

    added_count = 0
    error_count = 0

    for i, item_name in enumerate(items_list):
        clean_name = item_name.strip()
        if not clean_name:
            continue

        # ランダム値を生成
        unit_price = random.randint(100, 5000)
        manufacturer = random.choice(['メーカーA', 'メーカーB', 'メーカーC', 'メーカーD'])
        supplier = random.choice(['サプライヤー1', 'サプライヤー2', 'サプライヤー3'])

        item_data = {
            'item_code': f"{next_item_code:04d}",
            'item_name': clean_name,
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
                timeout=10,
                headers={'Content-Type': 'application/json'}
            )

            if response.status_code == 201:
                added_count += 1
                next_item_code += 1
                print(f"[{added_count:03d}] 追加完了 - コード: {item_data['item_code']}")
            else:
                error_count += 1
                print(f"[ERR] HTTP {response.status_code}")

        except Exception as e:
            error_count += 1
            print(f"[ERR] リクエストエラー")

        # 進捗表示
        if (added_count + error_count) % 20 == 0:
            print(f"進捗: {added_count + error_count} / {len(items_list)}")

        time.sleep(0.1)  # API負荷軽減

    print(f"\n最終結果:")
    print(f"  追加成功: {added_count} 件")
    print(f"  エラー: {error_count} 件")

if __name__ == "__main__":
    print("残りの品目データを追加中...")

    try:
        response = requests.get('http://127.0.0.1:5001/api/health', timeout=5)
        if response.status_code == 200:
            print("アプリ接続確認: OK")
            add_remaining_items()
        else:
            print("アプリ接続確認: NG")
    except:
        print("アプリ接続確認: 失敗")