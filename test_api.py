#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API動作テスト用スクリプト
"""

import requests
import json

def test_api():
    """API動作をテスト"""
    api_base = 'http://127.0.0.1:5001/api'

    # ヘルスチェック
    print("[TEST] ヘルスチェック")
    try:
        response = requests.get(f'{api_base}/health', timeout=5)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Error: {e}")

    print("\n[TEST] 品目一覧取得")
    try:
        response = requests.get(f'{api_base}/items', timeout=5)
        print(f"Status: {response.status_code}")
        result = response.json()
        print(f"成功: {result.get('success')}")
        print(f"総数: {result.get('pagination', {}).get('total', 'N/A')}")
    except Exception as e:
        print(f"Error: {e}")

    print("\n[TEST] 品目追加テスト")
    test_item = {
        'item_code': '9999',  # 追加
        'item_name': 'テスト品目',
        'unit': '個',
        'unit_price': 1000,
        'category': 'その他',
        'manufacturer': 'テストメーカー',
        'supplier': 'テストサプライヤー'
    }

    try:
        response = requests.post(
            f'{api_base}/items',
            json=test_item,
            timeout=10,
            headers={'Content-Type': 'application/json'}
        )
        print(f"Status: {response.status_code}")

        try:
            result = response.json()
            print(f"Response: {json.dumps(result, indent=2, ensure_ascii=False)}")
        except:
            print(f"Response Text: {response.text}")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_api()