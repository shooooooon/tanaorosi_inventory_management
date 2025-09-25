#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
品目検索機能モジュール
"""

import unicodedata
import re
from flask import request, jsonify, current_app
from sqlalchemy import or_, func
from src.models.inventory import Item


def normalize_text(text):
    """テキストを正規化（半角・全角統一、カタカナ・ひらがな統一）"""
    if not text:
        return ''

    # Unicode正規化（全角→半角、半角カタカナ→全角カタカナ）
    text = unicodedata.normalize('NFKC', text)

    # カタカナをひらがなに変換（全角カタカナ範囲を拡張）
    def katakana_to_hiragana(text):
        result = ''
        for char in text:
            # 全角カタカナ（ァ-ヿ）をひらがなに変換
            if 'ァ' <= char <= 'ヿ':
                # カタカナからひらがなへの変換（0x30A1-0x30F6 → 0x3041-0x3096）
                hiragana_code = ord(char) - 0x60
                if 0x3041 <= hiragana_code <= 0x3096:
                    result += chr(hiragana_code)
                else:
                    result += char
            else:
                result += char
        return result

    text = katakana_to_hiragana(text)

    # 小文字に変換
    text = text.lower()

    # 空白文字を除去
    text = re.sub(r'\s+', '', text)

    return text


def create_search_conditions(query_obj, search_text):
    """検索条件を作成（全角半角対応検索）"""
    if not search_text or len(search_text.strip()) < 1:
        return True  # 空の検索は全て返す

    original_search = search_text.strip()
    normalized_search = normalize_text(search_text)

    # 複数の検索パターンを作成
    patterns = []

    # 1. 元の検索語をそのまま使用
    patterns.append(original_search)

    # 2. 正規化された検索語（全角→半角変換済み）
    if normalized_search != original_search:
        patterns.append(normalized_search)

    # 3. 逆変換パターン：半角入力の場合は全角も試す
    # 半角文字を全角に変換したパターンも追加
    reverse_normalized = ''
    for char in original_search:
        if char == 'B':
            reverse_normalized += 'Ｂ'
        elif char == '-':
            reverse_normalized += '－'
        elif char == '1':
            reverse_normalized += '１'
        elif char == '2':
            reverse_normalized += '２'
        elif char == '3':
            reverse_normalized += '３'
        elif char == '4':
            reverse_normalized += '４'
        elif char == '5':
            reverse_normalized += '５'
        elif char == '6':
            reverse_normalized += '６'
        elif char == '7':
            reverse_normalized += '７'
        elif char == '8':
            reverse_normalized += '８'
        elif char == '9':
            reverse_normalized += '９'
        elif char == '0':
            reverse_normalized += '０'
        else:
            reverse_normalized += char

    if reverse_normalized != original_search:
        patterns.append(reverse_normalized)

    current_app.logger.info(f"検索語: '{original_search}' → 検索パターン: {patterns}")

    conditions = []

    # 各パターンに対して検索条件を作成
    for pattern in patterns:
        search_pattern = f'%{pattern}%'
        conditions.extend([
            func.lower(Item.item_code).like(search_pattern.lower()),
            func.lower(Item.item_name).like(search_pattern.lower()),
            func.lower(Item.manufacturer).like(search_pattern.lower()) if Item.manufacturer else False,
            func.lower(Item.supplier).like(search_pattern.lower()) if Item.supplier else False,
            func.lower(Item.category).like(search_pattern.lower()) if Item.category else False
        ])

    # 全ての条件のOR結合
    return or_(*[condition for condition in conditions if condition is not False])


def get_items():
    """品目一覧を取得（リアルタイム検索対応）"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        search = request.args.get('search', '').strip()
        category = request.args.get('category', '').strip()
        
        # デバッグ用: アプリケーションコンテキストでの直接クエリ確認
        total_items = Item.query.count()
        current_app.logger.info(f"API: 総品目数 {total_items} 件 (page={page}, per_page={per_page}, search='{search}', category='{category}')")
        
        query = Item.query
        if search:
            # 正規化された検索条件を使用
            query = query.filter(create_search_conditions(query, search))
        if category and category != 'すべてのカテゴリー':
            query = query.filter(Item.category == category)
        
        # クエリ前の件数確認
        query_count = query.count()
        current_app.logger.info(f"API: フィルター後の件数 {query_count} 件")
        
        pagination = query.order_by(Item.item_code.asc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        items = [item.to_dict() for item in pagination.items]
        
        current_app.logger.info(f"API: 実際に返す件数 {len(items)} 件")
        
        return jsonify({
            'success': True, 
            'items': items,
            'pagination': {
                'page': pagination.page, 
                'pages': pagination.pages, 
                'per_page': pagination.per_page,
                'total': pagination.total, 
                'has_next': pagination.has_next, 
                'has_prev': pagination.has_prev
            }
        }), 200
    except Exception as e:
        current_app.logger.error(f"Error getting items: {str(e)}")
        return jsonify({'success': False, 'message': '品目一覧の取得中にエラーが発生しました'}), 500


def search_items_realtime():
    """リアルタイム検索専用エンドポイント"""
    try:
        query_text = request.args.get('q', '').strip()
        category_filter = request.args.get('category', '').strip()
        limit = request.args.get('limit', 10, type=int)

        # 検索文字数制限を2文字以上に変更
        if not query_text or len(query_text) < 2:
            return jsonify({'success': True, 'items': [], 'total_count': 0}), 200

        # 正規化された検索条件を使用
        query = Item.query.filter(create_search_conditions(Item.query, query_text))

        # カテゴリー絞り込み機能
        if category_filter and category_filter != 'すべてのカテゴリー':
            query = query.filter(Item.category == category_filter)

        # 総件数を取得（検索結果件数表示用）
        total_count = query.count()

        # 結果を取得
        items = query.order_by(Item.item_code).limit(limit).all()

        return jsonify({
            'success': True,
            'items': [item.to_dict() for item in items],
            'total_count': total_count,
            'showing_count': len(items)
        }), 200
    except Exception as e:
        current_app.logger.error(f"Error searching items: {str(e)}")
        return jsonify({'success': False, 'message': '品目検索中にエラーが発生しました'}), 500