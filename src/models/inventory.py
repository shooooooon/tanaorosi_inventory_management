#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
改善版在庫管理システムのデータベースモデル
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class Item(db.Model):
    """品目マスタテーブル"""
    __tablename__ = 'items'
    
    id = db.Column(db.Integer, primary_key=True)
    item_code = db.Column(db.String(50), unique=True, nullable=False, index=True)
    item_name = db.Column(db.String(200), nullable=False, index=True)
    unit = db.Column(db.String(20), nullable=False)
    unit_price = db.Column(db.Float, nullable=False, default=0.0)
    category = db.Column(db.String(100), nullable=False, index=True)
    manufacturer = db.Column(db.String(200))
    supplier = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # リレーション
    inventory_records = db.relationship('InventoryRecord', backref='item', lazy='dynamic', cascade='all, delete-orphan')
    
    def to_dict(self):
        """辞書形式に変換"""
        return {
            'id': self.id,
            'item_code': self.item_code,
            'item_name': self.item_name,
            'unit': self.unit,
            'unit_price': self.unit_price,
            'category': self.category,
            'manufacturer': self.manufacturer,
            'supplier': self.supplier,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def get_current_quantity(self, inventory_date=None):
        """指定日の最新在庫数量を取得"""
        if inventory_date is None:
            inventory_date = datetime.now().date()
        
        latest_record = self.inventory_records.filter_by(inventory_date=inventory_date).first()
        return latest_record.quantity if latest_record else 0.0
    
    
    def __repr__(self):
        return f'<Item {self.item_code}: {self.item_name}>'

class InventoryRecord(db.Model):
    """棚卸記録テーブル"""
    __tablename__ = 'inventory_records'
    
    id = db.Column(db.Integer, primary_key=True)
    inventory_date = db.Column(db.Date, nullable=False, index=True)
    item_code = db.Column(db.String(50), db.ForeignKey('items.item_code'), nullable=False, index=True)
    quantity = db.Column(db.Float, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """辞書形式に変換"""
        return {
            'id': self.id,
            'inventory_date': self.inventory_date.isoformat() if self.inventory_date else None,
            'item_code': self.item_code,
            'quantity': self.quantity,
            'unit_price': self.unit_price,
            'total_amount': self.total_amount,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            # 関連する品目情報も含める
            'item_name': self.item.item_name if self.item else None,
            'unit': self.item.unit if self.item else None,
            'category': self.item.category if self.item else None,
            'manufacturer': self.item.manufacturer if self.item else None,
            'supplier': self.item.supplier if self.item else None
        }
    
    def __repr__(self):
        return f'<InventoryRecord {self.item_code}: {self.quantity}>'

class InventorySummary(db.Model):
    """棚卸集計テーブル（キャッシュ用）"""
    __tablename__ = 'inventory_summaries'
    
    id = db.Column(db.Integer, primary_key=True)
    inventory_date = db.Column(db.Date, nullable=False, index=True)
    category = db.Column(db.String(100), nullable=False, index=True)
    item_count = db.Column(db.Integer, nullable=False, default=0)
    total_quantity = db.Column(db.Float, nullable=False, default=0.0)
    total_amount = db.Column(db.Float, nullable=False, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """辞書形式に変換"""
        return {
            'id': self.id,
            'inventory_date': self.inventory_date.isoformat() if self.inventory_date else None,
            'category': self.category,
            'item_count': self.item_count,
            'total_quantity': self.total_quantity,
            'total_amount': self.total_amount,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<InventorySummary {self.inventory_date} {self.category}: {self.item_count}items>'

class SystemConfig(db.Model):
    """システム設定テーブル"""
    __tablename__ = 'system_configs'
    
    id = db.Column(db.Integer, primary_key=True)
    config_key = db.Column(db.String(100), unique=True, nullable=False, index=True)
    config_value = db.Column(db.Text)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """辞書形式に変換"""
        return {
            'id': self.id,
            'config_key': self.config_key,
            'config_value': self.config_value,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @classmethod
    def get_config(cls, key, default=None):
        """設定値を取得"""
        config = cls.query.filter_by(config_key=key).first()
        if config:
            try:
                # JSON形式の場合はパース
                return json.loads(config.config_value)
            except (json.JSONDecodeError, TypeError):
                return config.config_value
        return default
    
    @classmethod
    def set_config(cls, key, value, description=None):
        """設定値を保存"""
        config = cls.query.filter_by(config_key=key).first()
        
        # 値をJSON形式で保存（文字列以外の場合）
        if isinstance(value, (dict, list, bool, int, float)):
            config_value = json.dumps(value, ensure_ascii=False)
        else:
            config_value = str(value)
        
        if config:
            config.config_value = config_value
            if description:
                config.description = description
            config.updated_at = datetime.utcnow()
        else:
            config = cls(
                config_key=key,
                config_value=config_value,
                description=description
            )
            db.session.add(config)
        
        db.session.commit()
        return config
    
    def __repr__(self):
        return f'<SystemConfig {self.config_key}: {self.config_value[:50]}>'

def init_default_data():
    """初期データの投入"""
    try:
        # デフォルト設定の投入
        default_configs = [
            {
                'key': 'inventory_periods',
                'value': ['2025-03-31', '2025-09-30'],
                'description': '棚卸実施日（年2回、3月と9月末日）'
            },
            {
                'key': 'default_categories',
                'value': ['原材料', '機械部品', '電子部品', '完成品', 'その他'],
                'description': 'デフォルトカテゴリー一覧'
            },
            {
                'key': 'default_units',
                'value': ['個', 'kg', 'g', 'L', 'mL', 'm', 'cm', 'セット', '箱', '本', '枚'],
                'description': 'デフォルト単位一覧'
            },
            {
                'key': 'company_info',
                'value': {
                    'name': '株式会社サンプル',
                    'address': '東京都千代田区1-1-1',
                    'phone': '03-1234-5678'
                },
                'description': '会社情報'
            }
        ]
        
        for config_data in default_configs:
            existing = SystemConfig.query.filter_by(config_key=config_data['key']).first()
            if not existing:
                SystemConfig.set_config(
                    config_data['key'],
                    config_data['value'],
                    config_data['description']
                )
        
        # サンプル品目データの投入
        sample_items = [
            {
                'item_code': 'ITEM001',
                'item_name': '製品A',
                'unit': '個',
                'unit_price': 1000.0,
                'category': '電子部品',
                'manufacturer': 'ABC社',
                'supplier': 'サプライヤーA'
            },
            {
                'item_code': 'ITEM002',
                'item_name': '製品B',
                'unit': '個',
                'unit_price': 2500.0,
                'category': '機械部品',
                'manufacturer': 'XYZ社',
                'supplier': 'サプライヤーB'
            },
            {
                'item_code': 'ITEM003',
                'item_name': '製品C',
                'unit': 'kg',
                'unit_price': 500.0,
                'category': '原材料',
                'manufacturer': 'DEF社',
                'supplier': 'サプライヤーC'
            },
            {
                'item_code': 'ITEM004',
                'item_name': '製品D',
                'unit': '個',
                'unit_price': 1500.0,
                'category': '電子部品',
                'manufacturer': 'ABC社',
                'supplier': 'サプライヤーA'
            }
        ]
        
        for item_data in sample_items:
            existing = Item.query.filter_by(item_code=item_data['item_code']).first()
            if not existing:
                item = Item(**item_data)
                db.session.add(item)
        
        db.session.commit()
        print("初期データの投入が完了しました")
        
    except Exception as e:
        db.session.rollback()
        print(f"初期データ投入エラー: {str(e)}")
        raise

