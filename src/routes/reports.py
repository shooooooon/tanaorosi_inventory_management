#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
改善版レポート機能APIルート
"""

from flask import Blueprint, request, jsonify, send_file, current_app
from sqlalchemy import func, and_
from sqlalchemy.exc import SQLAlchemyError
from src.models.inventory import db, Item, InventoryRecord, SystemConfig
from datetime import datetime, date
import csv
import io

reports_bp = Blueprint('reports', __name__)

@reports_bp.route('/reports/generate', methods=['POST'])
def generate_report():
    """レポートを生成"""
    try:
        data = request.get_json() or {}
        start_date_str = data.get('start_date')
        end_date_str = data.get('end_date')
        category = data.get('category', '').strip()
        report_type = data.get('report_type', 'item')

        today = date.today()
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date() if start_date_str else today
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date() if end_date_str else today

        if report_type == 'category':
            report_data = generate_category_report(start_date, end_date, category)
        else:
            report_data = generate_item_report(start_date, end_date, category)
        
        return jsonify({'success': True, 'report': report_data}), 200

    except ValueError as e:
        return jsonify({'success': False, 'message': f'日付の形式が無効です: {e}'}), 400
    except Exception as e:
        current_app.logger.error(f"Error generating report: {str(e)}")
        return jsonify({'success': False, 'message': 'レポート生成に失敗しました'}), 500

def generate_item_report(start_date, end_date, category_filter=None):
    """品目別レポートを生成"""
    try:
        query = db.session.query(
            InventoryRecord.item_code, Item.item_name, Item.category, Item.unit,
            func.sum(InventoryRecord.quantity).label('total_quantity'),
            func.avg(InventoryRecord.unit_price).label('avg_unit_price'),
            func.sum(InventoryRecord.total_amount).label('total_amount')
        ).join(Item, InventoryRecord.item_code == Item.item_code).filter(
            InventoryRecord.inventory_date.between(start_date, end_date)
        )
        
        if category_filter and category_filter != 'すべてのカテゴリー':
            query = query.filter(Item.category == category_filter)
        
        results = query.group_by(InventoryRecord.item_code, Item.item_name, Item.category, Item.unit).order_by(Item.item_name).all()
        
        items = [dict(row._mapping) for row in results]
        summary = {
            'total_items': len(items),
            'total_quantity': sum(item['total_quantity'] for item in items),
            'total_amount': sum(item['total_amount'] for item in items)
        }
        
        return {
            'report_type': 'item', 'period': {'start_date': str(start_date), 'end_date': str(end_date)},
            'filter': {'category': category_filter or 'すべてのカテゴリー'},
            'summary': summary, 'items': items
        }
    except Exception as e:
        current_app.logger.error(f"Error in generate_item_report: {str(e)}")
        raise # Re-raise the exception to be caught by the main route handler

def generate_category_report(start_date, end_date, category_filter=None):
    """カテゴリー別レポートを生成"""
    try:
        query = db.session.query(
            Item.category,
            func.count(func.distinct(InventoryRecord.item_code)).label('item_count'),
            func.sum(InventoryRecord.quantity).label('total_quantity'),
            func.sum(InventoryRecord.total_amount).label('total_amount')
        ).join(Item, InventoryRecord.item_code == Item.item_code).filter(
            InventoryRecord.inventory_date.between(start_date, end_date)
        )

        if category_filter and category_filter != 'すべてのカテゴリー':
            query = query.filter(Item.category == category_filter)

        results = query.group_by(Item.category).order_by(Item.category).all()

        categories = [dict(row._mapping) for row in results]
        summary = {
            'total_categories': len(categories),
            'total_items': sum(cat['item_count'] for cat in categories),
            'total_quantity': sum(cat['total_quantity'] for cat in categories),
            'total_amount': sum(cat['total_amount'] for cat in categories)
        }

        return {
            'report_type': 'category',
            'period': {'start_date': str(start_date), 'end_date': str(end_date)},
            'filter': {'category': category_filter or 'すべてのカテゴリー'},
            'summary': summary,
            'categories': categories
        }
    except Exception as e:
        current_app.logger.error(f"Error in generate_category_report: {str(e)}")
        raise

@reports_bp.route('/reports/export/csv', methods=['POST'])
def export_csv():
    """CSVエクスポート"""
    try:
        # (Same logic as before to generate report_data)
        data = request.get_json() or {}
        start_date_str = data.get('start_date')
        end_date_str = data.get('end_date')
        category = data.get('category', '').strip()
        report_type = data.get('report_type', 'item')
        today = date.today()
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date() if start_date_str else today
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date() if end_date_str else today
        if report_type == 'category':
            report_data = generate_category_report(start_date, end_date, category)
        else:
            report_data = generate_item_report(start_date, end_date, category)

        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write headers and rows based on report_type
        if report_type == 'item':
            writer.writerow(['品目コード', '品目名', 'カテゴリー', '総数量', '単位', '平均単価', '総金額'])
            for item in report_data['items']:
                writer.writerow([
                    item['item_code'],
                    item['item_name'],
                    item['category'],
                    item['total_quantity'],
                    item['unit'],
                    item['avg_unit_price'],
                    item['total_amount']
                ])
        else: # category
            writer.writerow(['カテゴリー', '品目数', '総数量', '総金額'])
            for category in report_data['categories']:
                writer.writerow([
                    category['category'],
                    category['item_count'],
                    category['total_quantity'],
                    category['total_amount']
                ])

        # UTF-8 BOMを追加（Excelで正しく文字化けを防ぐため）
        csv_data = '\ufeff' + output.getvalue()
        bytes_output = io.BytesIO(csv_data.encode('utf-8'))
        output.close()

        return send_file(bytes_output, mimetype='text/csv', as_attachment=True, download_name=f'report_{report_type}.csv')

    except Exception as e:
        current_app.logger.error(f"Error exporting CSV: {str(e)}")
        return jsonify({'success': False, 'message': 'CSVエクスポートに失敗しました'}), 500