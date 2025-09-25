#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDFから品目データを抽出してAPI経由で追加するスクリプト
"""

import requests
import random
import time
import re

def extract_items_from_pdf_text():
    """PDFから抽出した品目データ"""
    # PDFから読み取った品目データ
    pdf_items = [
        "消火器取付金具",
        "消火器設置台用取扱説明板",
        "消火器設置台用フック",
        "内部照明反射鏡",
        "標準圧力計",
        "ボンベスパナ",
        "キャップスパナ",
        "ＨＷ－１０５ フックスパナ",
        "粉末薬剤回収袋",
        "Ａ－１２.４ 加圧ボンベ",
        "Ｂ－１２.４ 加圧ボンベ",
        "Ｂ－１７ 加圧ボンベ",
        "Ｂ－３０ 加圧ボンベ",
        "Ｂ－３８ 加圧ボンベ",
        "Ｃ－３０ 加圧ボンベ",
        "Ｃ－３０ＣＯ２ 加圧ボンベ",
        "Ｃ－３８ 加圧ボンベ",
        "Ｃ－６０ 加圧ボンベ",
        "Ｃ－６０㋚ 加圧ボンベ",
        "Ｃ－６０サＮ 加圧ボンベ",
        "Ｃ－６２㋚ＣＯ２ 加圧ボンベ",
        "ＰＥＰ－１０Ｎ",
        "ＭＥＡ１０Ｂ",
        "粉末５０型用ビニールカバー",
        "ＮＬＳＥ－２Ｓ",
        "ＡＬＳ－３",
        "エコベースN",
        "３００１ 温度ヒューズ(72℃）N64F用",
        "３００２ 温度ヒューズ(72℃）",
        "３００２ 温度ヒューズ(１２０℃)",
        "３００２ 温度ヒューズ(２８０℃)",
        "３０１０ 温度ヒューズ NS-1用",
        "３０１１ メタル温度ヒューズ(72℃）",
        "３０１２ 温度ヒューズ装置 NS-1セット",
        "３０１４ 温度ヒューズ(72℃）",
        "３０１５ 温度ヒューズ（100℃）",
        "３０１６ 温度ヒューズ（120℃）",
        "３０１７ 温度ヒューズ（150℃）",
        "３０１８ 温度ヒューズ（200℃）",
        "３０１９ 温度ヒューズ（７２℃）",
        "３０１９ 温度ヒューズ(１６０℃)",
        "３０２０ 温度ヒューズ（120℃）",
        "３０２１ 温度ヒューズ(280℃）",
        "３０２２ 棒温度ヒューズ(72℃）",
        "３０２２ 温度ヒューズ(２８０℃)",
        "３０３０ 温度ヒューズ（72℃）",
        "３０３０ 温度ヒューズ(２８０℃)",
        "３０３４ 温度ヒューズ装置(HF-1右)",
        "３０３５ 温度ヒューズ装置(HF-1左)",
        "３０３６ 温度ヒューズ（HF-1ヒューズのみ）",
        "３０３８ 温度ヒューズ（72℃）",
        "外付ヒューズ装置Ｎ型",
        "ヒューズホルダーＳ(７２℃)",
        "ヒューズホルダーＬ(１２０℃)",
        "ヒューズホルダー(プレート付)",
        "ヒューズホルダーＳ(７２℃)",
        "ヒューズホルダーＬ(７２℃)",
        "ヒューズホルダー(７２℃)",
        "ヒューズホルダー(１２０℃)",
        "ヒューズホルダー(２８０℃)",
        "ヒューズホルダーＬ(７２℃)",
        "ヒューズホルダーＬ(ヒューズなし)",
        "ヒューズホルダーＬＬ(ヒューズなし)",
        "ヒューズホルダー(７２℃)",
        "ヒューズホルダー(７２℃)",
        "ヒューズホルダーＳ(７２℃)",
        "ヒューズホルダーＬ(７２℃)",
        "３０１４温度ヒューズ(２８０℃)",
        "ヒューズホルダーＬ(７２℃)",
        "ヒューズホルダーＬ(２８０℃)",
        "ヒューズホルダーＬ(７２℃)",
        "３０３８ 温度ヒューズ（120℃）",
        "3037 温度ヒューズ（２８０℃）",
        "ＨＫ－３ 加熱試験器(支持棒付)",
        "ＨＫ－３用白金火口",
        "ＨＫ－３用支持棒金具",
        "ＨＫ－３用アーム取付ネジ(４ヶ入)",
        "ＨＫ－３用タンク保持筒用ピンナット(４ヶ入)",
        "新特支持棒(６.５ｍ)",
        "ＨＫ－３用３×１７段ローレット(３ヶ入)",
        "支持棒金具用上部金具",
        "支持棒金具用上部金具(ピンロック用)",
        "ＹＢＳ－０１Ｋ 加煙試験器(ヘッド)",
        "マノメーター ＮＴ－Ｔ－３",
        "マノメーター用Ｕ字管",
        "マノメーター用切換キー",
        "テストポンプ",
        "シリコンチューブ(１０ｃｍ)",
        "虫ゴム(３０ｃｍ)",
        "ダブルノズル(Ｃノズル)",
        "ピトーゲージ",
        "エポ４０Ａ",
        "圧力計 60mm 1/4AT 1.6Mpa",
        "バルブ圧力計 ４０Ａ",
        "デルター１用メスシリンダー",
        "Ｆ９２Ｎ トルクレンチ(ソケット３ヶ付)",
        "ＰＳ－２１０ 検電器",
        "テストハンマー １００ｇ",
        "ＳＧ－３ 純メタンガス",
        "ＨＦ０１２３４Ｚｅ ガスボンベ",
        "ＮＫＧ－２Ａ ガススプレー",
        "ＴＳＤ４００ ガススプレー",
        "ＦＴＧ－０１２ 加煙試験器(支持棒付)",
        "ＦＴＧ－０１２用ジャバラ",
        "ＦＴＧ－０１２用ボンベガイド金具",
        "ＦＴＧ－０１２用プラスチックノズル",
        "ＦＴＧ－０１２用ノズル押え",
        "ＦＴＧ－０１２用ノズル落下防止金具",
        "ＦＴＧＪ００１－Ｚ 加煙試験器(支持棒付)",
        "ＺＥＡＪ００１アダプター",
        "ＨＫ－３用ジョイント金具",
        "防火シャッタースケール",
        "新ビートル(２ｍ)",
        "ピンロック式長尺棒(６.７ｍ) 不良分",
        "ＴＳＤ５００ ガススプレー",
        "ＨＫ－３用燃料タンク(キャップ付）",
        "FZC014脱着器",
        "ベンジン（500mm）"
    ]

    # 電池・電子部品
    battery_items = [
        "２０－Ｓ１０１Ａ(２４Ｖ０.４５Ａｈ)",
        "２０－ＡＡ６００Ａ(２４Ｖ０.６Ａｈ･小)",
        "４HＲ－ＡＣ－ＴＬＢ",
        "４Ｎ０６ＤＡ",
        "３ＨＲ－ＣＹ－ＳＢ",
        "２０－Ｓ１０３Ａ(２４Ｖ３.５Ａｈ)",
        "ＦＫ８５９",
        "２０－Ｓ２０１Ａ(２４Ｖ０.２２５Ａｈ)",
        "３ＨＲ－ＡＨ－ＢＥＢ",
        "2H06DA",
        "FK787",
        "FK765"
    ]

    # ランプ・LED
    lamp_items = [
        "Ｔ１３Ｅ１２ ３Ｖ０．３Ａ",
        "Ｔ１３Ｅ１２ ６．３Ｖ０．１５Ａ",
        "Ｔ１３Ｅ１２ ８Ｖ０．１５Ａ",
        "Ｔ１３Ｅ１２ １２Ｖ０．１１Ａ",
        "Ｔ１３Ｅ１２ １８Ｖ０．１１Ａ",
        "Ｔ１３Ｅ１２ ２４Ｖ０．１１Ａ",
        "Ｔ１３Ｅ１２ ３０Ｖ２Ｗ",
        "Ｔ１３Ｅ１２ ３５Ｖ５Ｗ",
        "Ｔ１３Ｅ１２ ５０Ｖ５Ｗ",
        "Ｔ１３Ｅ１２ １１０Ｖ５Ｗ",
        "Ｔ１３Ｅ１２ １２０Ｖ５Ｗ",
        "Ｔ１３Ｅ１２ １４０Ｖ５Ｗ",
        "Ｔ１３Ｅ１２ ２２０Ｖ５Ｗ",
        "Ｔ１３Ｅ１２ ２５０Ｖ１０Ｗ"
    ]

    # ヒューズ類
    fuse_items = [
        "０１０２ ガラス管ヒューズ ０．５Ａ",
        "０１０３ ガラス管ヒューズ １Ａ",
        "０１０５ ガラス管ヒューズ ２Ａ",
        "０１０６ ガラス管ヒューズ ３Ａ",
        "０１０７ ガラス管ヒューズ ４Ａ",
        "０１０８ ガラス管ヒューズ ５Ａ",
        "０１０９ ガラス管ヒューズ ６Ａ",
        "０１１１ ガラス管ヒューズ １５Ａ",
        "０１１３ ガラス管ヒューズ ０．１Ａ",
        "ガラス管ヒューズ ２５Ａ",
        "ガラス管ヒューズ ６Ａ"
    ]

    return pdf_items + battery_items + lamp_items + fuse_items

def add_items_via_api():
    """API経由で品目を追加"""
    api_base = 'http://127.0.0.1:5001/api'

    # PDF品目リストを取得
    items_list = extract_items_from_pdf_text()

    print(f"[INFO] PDFから {len(items_list)} 件の品目データを抽出しました")

    # 現在の品目数を取得して、次の品目コードを決定
    try:
        items_response = requests.get(f'{api_base}/items?per_page=1', timeout=5)
        if items_response.status_code == 200:
            total_items = items_response.json().get('pagination', {}).get('total', 0)
            next_item_code = total_items + 1
        else:
            next_item_code = 1
    except:
        next_item_code = 1

    print(f"[INFO] 次の品目コードは {next_item_code:04d} から開始します")

    added_count = 0
    skipped_count = 0
    error_count = 0

    for i, item_name in enumerate(items_list):
        # 品目名をクリーンアップ
        clean_name = item_name.strip()
        if not clean_name:
            skipped_count += 1
            continue

        # ランダム値を生成
        unit_price = random.randint(100, 5000)
        manufacturer = random.choice(['メーカーA', 'メーカーB', 'メーカーC', 'メーカーD'])
        supplier = random.choice(['サプライヤー1', 'サプライヤー2', 'サプライヤー3'])

        # API経由で品目を追加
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
                result = response.json()
                if result.get('success'):
                    added_count += 1
                    next_item_code += 1
                    print(f"[ADD] {clean_name} (品目コード: {item_data['item_code']})")
                else:
                    skipped_count += 1
                    print(f"[SKIP] {clean_name}: {result.get('message', 'Unknown error')}")
            else:
                error_count += 1
                print(f"[ERROR] {clean_name}: HTTP {response.status_code}")

        except requests.exceptions.RequestException as e:
            error_count += 1
            print(f"[ERROR] APIリクエストエラー: {str(e)}")

        # API負荷軽減のため少し待機
        if (added_count + skipped_count + error_count) % 10 == 0:
            time.sleep(0.2)

        # 進捗表示
        if (added_count + skipped_count + error_count) % 25 == 0:
            print(f"[INFO] 処理済み: {added_count + skipped_count + error_count} / {len(items_list)}")

    print(f"\n[完了] 品目追加結果:")
    print(f"  正常追加: {added_count} 件")
    print(f"  スキップ: {skipped_count} 件")
    print(f"  エラー: {error_count} 件")
    print(f"  合計処理: {added_count + skipped_count + error_count} 件")

if __name__ == "__main__":
    print("[INFO] PDFから抽出した品目データをAPI経由で追加します")
    print("[INFO] カテゴリは全て「その他」で登録されます")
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