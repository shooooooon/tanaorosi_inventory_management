#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
検索機能テストスクリプト
"""

import requests
import time
import sys

def test_search_api():
    """検索APIをテストする"""
    base_url = 'http://127.0.0.1:5001'

    test_cases = [
        # 英数字の検索テスト
        {
            'query': 'B-12.4',
            'description': '半角英数字（型番）'
        },
        {
            'query': 'Ｂ－１２.４',
            'description': '全角英数字（型番）'
        },
        {
            'query': 'MC-1',
            'description': '半角英数字（製品コード）'
        },
        {
            'query': 'ＭＣ－１',
            'description': '全角英数字（製品コード）'
        },
        {
            'query': 'OK',
            'description': '半角英字（略語）'
        },
        {
            'query': 'ＯＫ',
            'description': '全角英字（略語）'
        },
        {
            'query': '加圧',
            'description': '日本語（漢字）'
        },
        {
            'query': 'かあつ',
            'description': 'ひらがな'
        },
    ]

    print('=== 検索機能テスト ===')
    print('サーバーの状態を確認中...')

    try:
        # ヘルスチェック
        response = requests.get(f'{base_url}/api/health', timeout=2)
        if response.status_code == 200:
            print('[OK] サーバー正常稼働中')
        else:
            print('[NG] サーバー応答エラー')
            return False
    except requests.exceptions.RequestException as e:
        print(f'[NG] サーバーに接続できません: {e}')
        print('Flaskアプリが起動していることを確認してください')
        return False

    print()
    print('検索テスト実行中...')
    success_count = 0
    total_count = len(test_cases)

    for i, test in enumerate(test_cases, 1):
        query = test['query']
        description = test['description']

        try:
            # 検索リクエスト
            response = requests.get(f'{base_url}/api/items', params={
                'search': query,
                'per_page': 5
            }, timeout=5)

            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    items = data.get('items', [])
                    total = data.get('pagination', {}).get('total', 0)

                    print(f'{i:2d}. {description}: "{query}"')
                    print(f'    結果: {total}件')

                    if items:
                        for item in items[:2]:  # 最初の2件を表示
                            print(f'      - {item.get("item_code")}: {item.get("item_name")}')
                        success_count += 1
                    else:
                        print('      (該当なし)')
                    print()
                else:
                    print(f'{i:2d}. {description}: "{query}" - APIエラー: {data.get("message", "不明")}')
            else:
                print(f'{i:2d}. {description}: "{query}" - HTTP {response.status_code}')

        except requests.exceptions.RequestException as e:
            print(f'{i:2d}. {description}: "{query}" - リクエストエラー: {e}')

        time.sleep(0.5)  # APIに負荷をかけないよう間隔を空ける

    print(f'検索テスト完了: {success_count}/{total_count} 件が結果を返しました')
    return success_count > 0

if __name__ == "__main__":
    success = test_search_api()
    sys.exit(0 if success else 1)