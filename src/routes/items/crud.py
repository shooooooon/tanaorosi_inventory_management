#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
品目CRUD操作モジュール
"""

from flask import request, jsonify, current_app
from sqlalchemy.exc import SQLAlchemyError
from src.models.inventory import db, Item
from datetime import datetime


def get_item_by_id(item_id):
    """単一品目を取得"""
    try:
        item = Item.query.get_or_404(item_id)
        return jsonify({'success': True, 'item': item.to_dict()}), 200
    except Exception as e:
        current_app.logger.error(f"Error getting item {item_id}: {str(e)}")
        return jsonify({'success': False, 'message': '品目の取得中にエラーが発生しました'}), 500


def create_item():
    """品目を作成"""
    data = request.get_json()
    if not data or not all(k in data for k in ['item_code', 'item_name', 'unit', 'unit_price', 'category']):
        return jsonify({'success': False, 'message': '必須項目が不足しています'}), 400
    
    try:
        if Item.query.filter_by(item_code=data['item_code']).first():
            return jsonify({'success': False, 'message': '品目コードが既に存在します'}), 400
            
        item = Item(
            item_code=data['item_code'], 
            item_name=data['item_name'], 
            unit=data['unit'],
            unit_price=float(data['unit_price']), 
            category=data['category'],
            manufacturer=data.get('manufacturer', ''), 
            supplier=data.get('supplier', '')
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


def delete_item(item_id):
    """品目を削除"""
    try:
        item = Item.query.get_or_404(item_id)

        # 正しい棚卸記録の存在チェック（item_codeベース）
        from src.models.inventory import InventoryRecord
        existing_records = InventoryRecord.query.filter_by(item_code=item.item_code).count()
        current_app.logger.info(f"品目削除チェック: ID={item_id}, コード={item.item_code}, 棚卸記録={existing_records}件")

        if existing_records > 0:
            current_app.logger.warning(f"削除拒否: 品目ID={item_id}（コード={item.item_code}）には{existing_records}件の棚卸記録が存在")
            return jsonify({'success': False, 'message': 'この品目には棚卸記録が存在するため削除できません'}), 400

        db.session.delete(item)
        db.session.commit()
        current_app.logger.info(f"品目削除完了: ID={item_id}, コード={item.item_code}")
        return jsonify({'success': True, 'message': '品目を削除しました'}), 200
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB Error on item deletion {item_id}: {str(e)}")
        return jsonify({'success': False, 'message': 'データベースエラーが発生しました'}), 500
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Unexpected Error on item deletion {item_id}: {str(e)}")
        return jsonify({'success': False, 'message': 'システムエラーが発生しました'}), 500


def generate_item_code():
    """13桁品目コードを自動生成"""
    from sqlalchemy import func
    try:
        all_codes = db.session.query(Item.item_code).filter(func.length(Item.item_code) == 13).all()
        max_num = 0
        for (code,) in all_codes:
            if code.isdigit():
                max_num = max(max_num, int(code))
        new_code = f'{max_num + 1:013d}'
        return jsonify({'success': True, 'item_code': new_code, 'message': f'13桁品目コード({new_code})を生成しました'}), 200
    except Exception as e:
        current_app.logger.error(f"Error generating item code: {str(e)}")
        return jsonify({'success': False, 'message': '品目コードの生成に失敗しました'}), 500


def get_units():
    """単位一覧を取得"""
    try:
        # デフォルト単位リスト
        default_units = ['個', '台', 'セット', '枚', '本', 'm', 'mm', 'cm', 'kg', 'g', 'L', 'ml']

        # データベースから使用中の単位を取得
        db_units = db.session.query(Item.unit).distinct().all()
        db_unit_list = [unit[0] for unit in db_units if unit[0]]

        # デフォルト単位と使用中単位を統合（重複除去）
        all_units = list(set(default_units + db_unit_list))
        unit_list = sorted(all_units)

        return jsonify({'success': True, 'units': unit_list}), 200
    except Exception as e:
        current_app.logger.error(f"Error getting units: {str(e)}")
        return jsonify({'success': False, 'message': '単位一覧の取得に失敗しました'}), 500