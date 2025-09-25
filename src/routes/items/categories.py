#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
カテゴリー管理機能モジュール
"""

from flask import request, jsonify, current_app
from sqlalchemy.exc import SQLAlchemyError
from src.models.inventory import db, Item, SystemConfig


def get_categories():
    """カテゴリー一覧を取得"""
    try:
        # 品目から使用中のカテゴリーを取得
        item_categories = db.session.query(Item.category).distinct().all()
        item_category_list = [cat[0] for cat in item_categories if cat[0]]
        
        # SystemConfigから登録済みカテゴリーを取得
        stored_categories = SystemConfig.get_config('categories', [])
        if isinstance(stored_categories, str):
            import json
            try:
                stored_categories = json.loads(stored_categories)
            except:
                stored_categories = []
        
        # 両方を合わせて重複を排除
        all_categories = list(set(item_category_list + stored_categories))
        category_list = sorted(all_categories)
        
        return jsonify({'success': True, 'categories': category_list}), 200
    except Exception as e:
        current_app.logger.error(f"Error getting categories: {str(e)}")
        return jsonify({'success': False, 'message': 'カテゴリー一覧の取得に失敗しました'}), 500


def add_category():
    """新しいカテゴリーを追加"""
    data = request.get_json()
    category_name = data.get('category_name', '').strip()
    if not category_name:
        return jsonify({'success': False, 'message': 'カテゴリー名を入力してください'}), 400

    try:
        # 既存のカテゴリー一覧を取得
        stored_categories = SystemConfig.get_config('categories', [])
        if isinstance(stored_categories, str):
            import json
            try:
                stored_categories = json.loads(stored_categories)
            except:
                stored_categories = []
        
        # 品目から使用中のカテゴリーも確認
        item_categories = db.session.query(Item.category).distinct().all()
        item_category_list = [cat[0] for cat in item_categories if cat[0]]
        
        all_existing = set(stored_categories + item_category_list)
        
        if category_name in all_existing:
            return jsonify({'success': False, 'message': 'このカテゴリーは既に存在します'}), 400
        
        # 新しいカテゴリーを追加
        stored_categories.append(category_name)
        SystemConfig.set_config('categories', stored_categories, 'カテゴリー一覧')
        
        return jsonify({'success': True, 'message': 'カテゴリーが追加されました'}), 201
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB Error on category creation: {str(e)}")
        return jsonify({'success': False, 'message': 'データベースエラーが発生しました'}), 500
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Unexpected Error on category creation: {str(e)}")
        return jsonify({'success': False, 'message': 'システムエラーが発生しました'}), 500


def delete_category(category_name):
    """カテゴリーを削除"""
    try:
        # 使用中の品目があるかチェック
        items_using_category = Item.query.filter(Item.category == category_name).count()
        if items_using_category > 0:
            return jsonify({
                'success': False, 
                'message': f'このカテゴリーは{items_using_category}個の品目で使用されているため削除できません。'
            }), 400
        
        # SystemConfigから削除
        stored_categories = SystemConfig.get_config('categories', [])
        if isinstance(stored_categories, str):
            import json
            try:
                stored_categories = json.loads(stored_categories)
            except:
                stored_categories = []
        
        if category_name in stored_categories:
            stored_categories.remove(category_name)
            SystemConfig.set_config('categories', stored_categories, 'カテゴリー一覧')
        
        return jsonify({'success': True, 'message': 'カテゴリーが削除されました'}), 200
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB Error on category deletion: {str(e)}")
        return jsonify({'success': False, 'message': 'データベースエラーが発生しました'}), 500
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Unexpected Error on category deletion: {str(e)}")
        return jsonify({'success': False, 'message': 'システムエラーが発生しました'}), 500


def update_category(old_name):
    """カテゴリー名を変更"""
    data = request.get_json()
    new_name = data.get('new_name', '').strip()
    if not new_name or old_name == new_name:
        return jsonify({'success': False, 'message': '無効なカテゴリー名です'}), 400

    try:
        # 新しい名前が既に存在するかチェック
        if Item.query.filter(Item.category == new_name).first():
            return jsonify({'success': False, 'message': '新しいカテゴリー名は既に存在します'}), 400

        # 該当カテゴリーを使用している品目を更新
        items_to_update = Item.query.filter(Item.category == old_name).all()
        for item in items_to_update:
            item.category = new_name
        
        # SystemConfigの更新等も必要だが現在は品目の更新のみ
        db.session.commit()
        return jsonify({
            'success': True, 
            'message': f'カテゴリー名を変更しました（{len(items_to_update)}個の品目が更新されました）'
        }), 200
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB Error on category update: {str(e)}")
        return jsonify({'success': False, 'message': 'データベースエラーが発生しました'}), 500
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Unexpected Error on category update: {str(e)}")
        return jsonify({'success': False, 'message': 'システムエラーが発生しました'}), 500


def get_category_usage():
    """カテゴリー使用状況を取得"""
    try:
        from sqlalchemy import func
        categories_with_count = db.session.query(
            Item.category, 
            func.count(Item.id).label('count')
        ).group_by(Item.category).all()
        
        usage_data = [
            {'category': cat, 'item_count': count} 
            for cat, count in categories_with_count if cat
        ]
        
        return jsonify({'success': True, 'usage': usage_data}), 200
    except Exception as e:
        current_app.logger.error(f"Error getting category usage: {str(e)}")
        return jsonify({'success': False, 'message': 'カテゴリー使用状況の取得に失敗しました'}), 500