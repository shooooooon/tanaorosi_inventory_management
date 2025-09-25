#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
品目管理APIルート - リファクタリング版
各機能をモジュールに分割し、保守性を向上

構成:
- items/crud.py: CRUD操作
- items/search.py: 検索機能  
- items/categories.py: カテゴリー管理
- items/__init__.py: Blueprint統合
"""

# 新しいモジュール構成から items_bp をインポート
from .items import items_bp

# 互換性のためのエクスポート
__all__ = ['items_bp']