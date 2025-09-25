#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
品目管理モジュール - Blueprint構成
"""

from flask import Blueprint
from .crud import (
    get_item_by_id, create_item, update_item, delete_item, 
    generate_item_code, get_units
)
from .search import get_items, search_items_realtime
from .categories import (
    get_categories, add_category, delete_category, 
    update_category, get_category_usage
)

# Blueprintの作成
items_bp = Blueprint('items', __name__)

# 検索関連エンドポイント
items_bp.add_url_rule('/items', view_func=get_items, methods=['GET'])
items_bp.add_url_rule('/items/search', view_func=search_items_realtime, methods=['GET'])

# CRUD関連エンドポイント
items_bp.add_url_rule('/items/<int:item_id>', view_func=get_item_by_id, methods=['GET'])
items_bp.add_url_rule('/items', view_func=create_item, methods=['POST'])
items_bp.add_url_rule('/items/<int:item_id>', view_func=update_item, methods=['PUT'])
items_bp.add_url_rule('/items/<int:item_id>', view_func=delete_item, methods=['DELETE'])
items_bp.add_url_rule('/items/generate-code', view_func=generate_item_code, methods=['POST'])
items_bp.add_url_rule('/items/units', view_func=get_units, methods=['GET'])

# カテゴリー関連エンドポイント
items_bp.add_url_rule('/items/categories', view_func=get_categories, methods=['GET'])
items_bp.add_url_rule('/items/categories', view_func=add_category, methods=['POST'])
items_bp.add_url_rule('/items/categories/<category_name>', view_func=delete_category, methods=['DELETE'])
items_bp.add_url_rule('/items/categories/<old_name>', view_func=update_category, methods=['PUT'])
items_bp.add_url_rule('/items/categories/usage', view_func=get_category_usage, methods=['GET'])

__all__ = ['items_bp']