#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
改善版棚卸入力APIルート
"""

from flask import Blueprint, request, jsonify, current_app
from sqlalchemy import func, and_, or_
from sqlalchemy.exc import SQLAlchemyError
from src.models.inventory import db, Item, InventoryRecord, InventorySummary, SystemConfig
from datetime import datetime, date

inventory_bp = Blueprint('inventory', __name__)

@inventory_bp.route('/inventory/records', methods=['GET'])
def get_inventory_records():
    """棚卸記録一覧を取得"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        start_date_str = request.args.get('start_date')
        end_date_str = request.args.get('end_date')
        category = request.args.get('category', '').strip()
        
        query = InventoryRecord.query.join(Item)
        
        if start_date_str:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            query = query.filter(InventoryRecord.inventory_date >= start_date)
        if end_date_str:
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            query = query.filter(InventoryRecord.inventory_date <= end_date)
        if category and category != 'すべてのカテゴリー':
            query = query.filter(Item.category == category)
            
        pagination = query.order_by(InventoryRecord.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
        records = [record.to_dict() for record in pagination.items]
        
        return jsonify({
            'success': True, 'records': records,
            'pagination': {
                'page': pagination.page, 'pages': pagination.pages, 'per_page': pagination.per_page,
                'total': pagination.total, 'has_next': pagination.has_next, 'has_prev': pagination.has_prev
            }
        }), 200
    except Exception as e:
        current_app.logger.error(f"Error getting inventory records: {str(e)}")
        return jsonify({'success': False, 'message': '棚卸記録の取得に失敗しました'}), 500

@inventory_bp.route('/inventory/records', methods=['POST'])
def create_inventory_record():
    """棚卸記録を作成"""
    data = request.get_json()
    if not data or not all(k in data for k in ['inventory_date', 'item_code', 'quantity']):
        return jsonify({'success': False, 'message': '必須項目が不足しています'}), 400

    try:
        item = Item.query.filter_by(item_code=data['item_code']).first()
        if not item:
            return jsonify({'success': False, 'message': '指定された品目コードが存在しません'}), 400

        inventory_date = datetime.strptime(data['inventory_date'], '%Y-%m-%d').date()
        quantity = float(data['quantity'])
        if quantity < 0:
            return jsonify({'success': False, 'message': '数量は0以上である必要があります'}), 400

        if InventoryRecord.query.filter_by(inventory_date=inventory_date, item_code=data['item_code']).first():
            return jsonify({'success': False, 'message': 'この日付・品目の記録は既に存在します。'}), 400

        unit_price = data.get('unit_price', item.unit_price)
        total_amount = quantity * unit_price

        record = InventoryRecord(
            inventory_date=inventory_date, item_code=data['item_code'], quantity=quantity,
            unit_price=unit_price, total_amount=total_amount, notes=data.get('notes', '')
        )
        db.session.add(record)
        db.session.commit()
        return jsonify({'success': True, 'message': '棚卸記録を保存しました', 'record': record.to_dict()}), 201

    except (ValueError, TypeError) as e:
        return jsonify({'success': False, 'message': f'入力データが無効です: {e}'}), 400
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB Error on inventory creation: {str(e)}")
        return jsonify({'success': False, 'message': 'データベースエラーが発生しました'}), 500
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Unexpected Error on inventory creation: {str(e)}")
        return jsonify({'success': False, 'message': 'システムエラーが発生しました'}), 500

@inventory_bp.route('/inventory/records/<int:record_id>', methods=['PUT'])
def update_inventory_record(record_id):
    """棚卸記録を更新"""
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'データがありません'}), 400

    try:
        record = InventoryRecord.query.get_or_404(record_id)
        if 'quantity' in data:
            record.quantity = float(data['quantity'])
        if 'unit_price' in data:
            record.unit_price = float(data['unit_price'])
        
        record.total_amount = record.quantity * record.unit_price
        record.updated_at = datetime.utcnow()
        db.session.commit()
        return jsonify({'success': True, 'message': '棚卸記録を更新しました', 'record': record.to_dict()}), 200

    except (ValueError, TypeError) as e:
        return jsonify({'success': False, 'message': f'入力データが無効です: {e}'}), 400
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB Error on inventory update {record_id}: {str(e)}")
        return jsonify({'success': False, 'message': 'データベースエラーが発生しました'}), 500
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Unexpected Error on inventory update {record_id}: {str(e)}")
        return jsonify({'success': False, 'message': 'システムエラーが発生しました'}), 500

@inventory_bp.route('/inventory/records/<int:record_id>', methods=['DELETE'])
def delete_inventory_record(record_id):
    """棚卸記録を削除"""
    try:
        record = InventoryRecord.query.get_or_404(record_id)
        db.session.delete(record)
        db.session.commit()
        return jsonify({'success': True, 'message': '棚卸記録を削除しました'}), 200

    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB Error on inventory deletion {record_id}: {str(e)}")
        return jsonify({'success': False, 'message': 'データベースエラーが発生しました'}), 500
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Unexpected Error on inventory deletion {record_id}: {str(e)}")
        return jsonify({'success': False, 'message': 'システムエラーが発生しました'}), 500

# ... (The rest of the GET routes can also be wrapped for logging consistency)

@inventory_bp.route('/inventory/dashboard', methods=['GET'])
def get_dashboard_data():
    """ダッシュボード用データを取得"""
    try:
        target_date = date.today()
        total_items = Item.query.count()
        inventoried_items = db.session.query(func.count(func.distinct(InventoryRecord.item_code))).filter(InventoryRecord.inventory_date == target_date).scalar() or 0
        progress_rate = (inventoried_items / total_items * 100) if total_items > 0 else 0
        total_amount = db.session.query(func.sum(InventoryRecord.total_amount)).filter(InventoryRecord.inventory_date == target_date).scalar() or 0
        
        # More complex queries follow...
        
        return jsonify({
            'success': True,
            'dashboard': {
                'total_items': total_items,
                'inventoried_items': inventoried_items,
                'progress_rate': round(progress_rate, 1),
                'total_amount': total_amount,
                # ... other data
            }
        }), 200
    except Exception as e:
        current_app.logger.error(f"Error getting dashboard data: {str(e)}")
        return jsonify({'success': False, 'message': 'ダッシュボードデータの取得に失敗しました'}), 500

@inventory_bp.route('/inventory/current-date', methods=['GET'])
def get_current_inventory_date():
    """現在の棚卸日を取得"""
    try:
        current_date_config = SystemConfig.get_config('current_inventory_date')
        if current_date_config:
            current_date = current_date_config
        else:
            # デフォルト値として今日の日付を設定
            current_date = date.today().strftime('%Y-%m-%d')
            SystemConfig.set_config('current_inventory_date', current_date, '現在の棚卸日設定')
            db.session.commit()
        
        # 日付オブジェクトを作成してフォーマット
        date_obj = datetime.strptime(current_date, '%Y-%m-%d').date()
        formatted_date = date_obj.strftime('%Y年%m月%d日')

        return jsonify({
            'success': True,
            'current_date': current_date,
            'formatted_date': formatted_date
        }), 200
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB Error on getting inventory date: {str(e)}")
        return jsonify({'success': False, 'message': 'データベースエラーが発生しました'}), 500
    except Exception as e:
        current_app.logger.error(f"Unexpected Error on getting inventory date: {str(e)}")
        return jsonify({'success': False, 'message': 'システムエラーが発生しました'}), 500

@inventory_bp.route('/inventory/current-date', methods=['PUT'])
def update_current_inventory_date():
    """棚卸日を更新"""
    data = request.get_json()
    new_date_str = data.get('inventory_date')
    if not new_date_str:
        return jsonify({'success': False, 'message': '棚卸日は必須です'}), 400

    try:
        date_obj = datetime.strptime(new_date_str, '%Y-%m-%d').date()
        SystemConfig.set_config('current_inventory_date', new_date_str, '現在の棚卸日設定')
        db.session.commit()
        formatted_date = date_obj.strftime('%Y年%m月%d日')
        return jsonify({
            'success': True,
            'current_date': new_date_str,
            'formatted_date': formatted_date,
            'message': f'棚卸日を{formatted_date}に設定しました'
        }), 200
    except ValueError:
        return jsonify({'success': False, 'message': '日付の形式が正しくありません（YYYY-MM-DD）'}), 400
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB Error on inventory date update: {str(e)}")
        return jsonify({'success': False, 'message': 'データベースエラーが発生しました'}), 500
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Unexpected Error on inventory date update: {str(e)}")
        return jsonify({'success': False, 'message': 'システムエラーが発生しました'}), 500
