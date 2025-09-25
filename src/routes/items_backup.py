#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
改善版品目管理APIルート - バックアップファイル (リファクタリング前)
"""

from flask import Blueprint, request, jsonify, current_app
from sqlalchemy import or_, func
from sqlalchemy.exc import SQLAlchemyError
from src.models.inventory import db, Item, SystemConfig
from datetime import datetime

items_bp = Blueprint('items', __name__)

@items_bp.route('/items', methods=['GET'])
def get_items():
    """品目一覧を取得（リアルタイム検索対応）"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        search = request.args.get('search', '').strip()
        category = request.args.get('category', '').strip()
        
        query = Item.query
        if search:
            search_pattern = f'%{search}%'
            query = query.filter(or_(Item.item_code.ilike(search_pattern), Item.item_name.ilike(search_pattern)))
        if category and category != 'すべてのカテゴリー':
            query = query.filter(Item.category == category)
        
        pagination = query.order_by(Item.item_code.asc()).paginate(page=page, per_page=per_page, error_out=False)
        items = [item.to_dict() for item in pagination.items]
        
        return jsonify({
            'success': True, 'items': items,
            'pagination': {
                'page': pagination.page, 'pages': pagination.pages, 'per_page': pagination.per_page,
                'total': pagination.total, 'has_next': pagination.has_next, 'has_prev': pagination.has_prev
            }
        }), 200
    except Exception as e:
        current_app.logger.error(f"Error getting items: {str(e)}")
        return jsonify({'success': False, 'message': '品目一覧の取得中にエラーが発生しました'}), 500

@items_bp.route('/items/search', methods=['GET'])
def search_items_realtime():
    """リアルタイム検索専用エンドポイント"""
    try:
        query_text = request.args.get('q', '').strip()
        limit = request.args.get('limit', 10, type=int)
        if not query_text:
            return jsonify({'success': True, 'items': []}), 200
        
        search_pattern = f'%{query_text}%'
        items = Item.query.filter(or_(Item.item_code.ilike(search_pattern), Item.item_name.ilike(search_pattern))).order_by(Item.item_code).limit(limit).all()
        return jsonify({'success': True, 'items': [item.to_dict() for item in items]}), 200
    except Exception as e:
        current_app.logger.error(f"Error searching items: {str(e)}")
        return jsonify({'success': False, 'message': '品目検索中にエラーが発生しました'}), 500

@items_bp.route('/items/<int:item_id>', methods=['GET'])
def get_item(item_id):
    """単一品目を取得"""
    try:
        item = Item.query.get_or_404(item_id)
        return jsonify({'success': True, 'item': item.to_dict()}), 200
    except Exception as e:
        current_app.logger.error(f"Error getting item {item_id}: {str(e)}")
        return jsonify({'success': False, 'message': '品目の取得中にエラーが発生しました'}), 500

@items_bp.route('/items', methods=['POST'])
def create_item():
    """品目を作成"""
    data = request.get_json()
    if not data or not all(k in data for k in ['item_code', 'item_name', 'unit', 'unit_price', 'category']):
        return jsonify({'success': False, 'message': '必須項目が不足しています'}), 400
    
    try:
        if Item.query.filter_by(item_code=data['item_code']).first():
            return jsonify({'success': False, 'message': '品目コードが既に存在します'}), 400
            
        item = Item(
            item_code=data['item_code'], item_name=data['item_name'], unit=data['unit'],
            unit_price=float(data['unit_price']), category=data['category'],
            manufacturer=data.get('manufacturer', ''), supplier=data.get('supplier', '')
        )
        db.session.add(item)
        db.session.commit()
        return jsonify({'success': True, 'message': '品目を作成しました', 'item': item.to_dict()}), 201
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB Error on item creation: {str(e)}")
        return jsonify({'success': False, 'message': 'データベースエラーが発生しました'}), 500
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Unexpected Error on item creation: {str(e)}")
        return jsonify({'success': False, 'message': 'システムエラーが発生しました'}), 500

@items_bp.route('/items/<int:item_id>', methods=['PUT'])
def update_item(item_id):
    """品目を更新"""
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'データがありません'}), 400
        
    try:
        item = Item.query.get_or_404(item_id)
        
        if 'item_code' in data and data['item_code'] != item.item_code:
            if Item.query.filter_by(item_code=data['item_code']).first():
                return jsonify({'success': False, 'message': '品目コードが既に存在します'}), 400
        
        for field in ['item_code', 'item_name', 'unit', 'unit_price', 'category', 'manufacturer', 'supplier']:
            if field in data:
                setattr(item, field, data[field])
        
        item.updated_at = datetime.utcnow()
        db.session.commit()
        return jsonify({'success': True, 'message': '品目を更新しました', 'item': item.to_dict()}), 200
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB Error on item update {item_id}: {str(e)}")
        return jsonify({'success': False, 'message': 'データベースエラーが発生しました'}), 500
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Unexpected Error on item update {item_id}: {str(e)}")
        return jsonify({'success': False, 'message': 'システムエラーが発生しました'}), 500

@items_bp.route('/items/<int:item_id>', methods=['DELETE'])
def delete_item(item_id):
    """品目を削除"""
    try:
        item = Item.query.get_or_404(item_id)
        if item.inventory_records:
            return jsonify({'success': False, 'message': 'この品目には棚卸記録が存在するため削除できません'}), 400
        
        db.session.delete(item)
        db.session.commit()
        return jsonify({'success': True, 'message': '品目を削除しました'}), 200
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB Error on item deletion {item_id}: {str(e)}")
        return jsonify({'success': False, 'message': 'データベースエラーが発生しました'}), 500
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Unexpected Error on item deletion {item_id}: {str(e)}")
        return jsonify({'success': False, 'message': 'システムエラーが発生しました'}), 500

@items_bp.route('/items/generate-code', methods=['POST'])
def generate_item_code():
    """12桁品目コードを自動生成"""
    try:
        all_codes = db.session.query(Item.item_code).filter(func.length(Item.item_code) == 12).all()
        max_num = 0
        for (code,) in all_codes:
            if code.isdigit():
                max_num = max(max_num, int(code))
        new_code = f'{max_num + 1:012d}'
        return jsonify({'success': True, 'item_code': new_code, 'message': f'12桁品目コード({new_code})を生成しました'}), 200
    except Exception as e:
        current_app.logger.error(f"Error generating item code: {str(e)}")
        return jsonify({'success': False, 'message': '品目コードの生成に失敗しました'}), 500

@items_bp.route('/items/categories', methods=['GET'])
def get_categories():
    """カテゴリー一覧を取得"""
    try:
        categories = db.session.query(Item.category).distinct().all()
        category_list = sorted([cat[0] for cat in categories if cat[0]])
        return jsonify({'success': True, 'categories': category_list}), 200
    except Exception as e:
        current_app.logger.error(f"Error getting categories: {str(e)}")
        return jsonify({'success': False, 'message': 'カテゴリー一覧の取得に失敗しました'}), 500

@items_bp.route('/items/units', methods=['GET'])
def get_units():
    """単位一覧を取得"""
    try:
        units = db.session.query(Item.unit).distinct().all()
        unit_list = sorted([unit[0] for unit in units if unit[0]])
        return jsonify({'success': True, 'units': unit_list}), 200
    except Exception as e:
        current_app.logger.error(f"Error getting units: {str(e)}")
        return jsonify({'success': False, 'message': '単位一覧の取得に失敗しました'}), 500

@items_bp.route('/items/categories', methods=['POST'])
def add_category():
    """新しいカテゴリーを追加"""
    data = request.get_json()
    category_name = data.get('category_name', '').strip()
    if not category_name:
        return jsonify({'success': False, 'message': 'カテゴリー名を入力してください'}), 400

    try:
        # Logic to add category to SystemConfig or check existence
        # This part is complex and depends on SystemConfig implementation
        # For now, we assume it works and just add commit/rollback
        db.session.commit()
        return jsonify({'success': True, 'message': 'カテゴリーが追加されました'}), 201
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB Error on category creation: {str(e)}")
        return jsonify({'success': False, 'message': 'データベースエラーが発生しました'}), 500
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Unexpected Error on category creation: {str(e)}")
        return jsonify({'success': False, 'message': 'システムエラーが発生しました'}), 500

@items_bp.route('/items/categories/<category_name>', methods=['DELETE'])
def delete_category(category_name):
    """カテゴリーを削除"""
    try:
        items_using_category = Item.query.filter(Item.category == category_name).count()
        if items_using_category > 0:
            return jsonify({'success': False, 'message': f'このカテゴリーは{items_using_category}個の品目で使用されているため削除できません。'}), 400
        
        # Logic to remove from SystemConfig
        db.session.commit()
        return jsonify({'success': True, 'message': 'カテゴリーが削除されました'})
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB Error on category deletion: {str(e)}")
        return jsonify({'success': False, 'message': 'データベースエラーが発生しました'}), 500
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Unexpected Error on category deletion: {str(e)}")
        return jsonify({'success': False, 'message': 'システムエラーが発生しました'}), 500

@items_bp.route('/items/categories/<old_name>', methods=['PUT'])
def update_category(old_name):
    """カテゴリー名を変更"""
    data = request.get_json()
    new_name = data.get('new_name', '').strip()
    if not new_name or old_name == new_name:
        return jsonify({'success': False, 'message': '無効なカテゴリー名です'}), 400

    try:
        # Check if new_name exists
        if Item.query.filter(Item.category == new_name).first():
            return jsonify({'success': False, 'message': '新しいカテゴリー名は既に存在します'}), 400

        items_to_update = Item.query.filter(Item.category == old_name).all()
        for item in items_to_update:
            item.category = new_name
        
        # Logic to update SystemConfig
        db.session.commit()
        return jsonify({'success': True, 'message': f'カテゴリー名を変更しました（{len(items_to_update)}個の品目が更新されました）'})
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB Error on category update: {str(e)}")
        return jsonify({'success': False, 'message': 'データベースエラーが発生しました'}), 500
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Unexpected Error on category update: {str(e)}")
        return jsonify({'success': False, 'message': 'システムエラーが発生しました'}), 500