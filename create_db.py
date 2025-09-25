#!/usr/bin/env python3
"""
データベース初期化スクリプト
"""

import sqlite3
from datetime import datetime

def create_database():
    """データベースとテーブルを作成"""
    conn = sqlite3.connect('inventory.db')
    cursor = conn.cursor()
    
    # itemsテーブル作成
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_code VARCHAR(50) UNIQUE NOT NULL,
        item_name VARCHAR(200) NOT NULL,
        unit VARCHAR(20) NOT NULL,
        unit_price FLOAT NOT NULL DEFAULT 0.0,
        category VARCHAR(100) NOT NULL,
        manufacturer VARCHAR(200),
        supplier VARCHAR(200),
        alert_quantity FLOAT NOT NULL DEFAULT 0.0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # inventory_recordsテーブル作成
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS inventory_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        inventory_date DATE NOT NULL,
        item_code VARCHAR(50) NOT NULL,
        quantity FLOAT NOT NULL,
        unit_price FLOAT NOT NULL,
        total_amount FLOAT NOT NULL,
        notes TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (item_code) REFERENCES items (item_code)
    )
    ''')
    
    # system_configsテーブル作成
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS system_configs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        config_key VARCHAR(100) UNIQUE NOT NULL,
        config_value TEXT,
        description TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # サンプルデータ投入
    sample_items = [
        ('ITEM001', '製品A', '個', 1000.0, '電子部品', 'ABC社', 'サプライヤーA', 10.0),
        ('ITEM002', '製品B', '個', 2500.0, '機械部品', 'XYZ社', 'サプライヤーB', 5.0),
        ('ITEM003', '製品C', 'kg', 500.0, '原材料', 'DEF社', 'サプライヤーC', 20.0),
    ]
    
    for item in sample_items:
        cursor.execute('''
        INSERT OR IGNORE INTO items 
        (item_code, item_name, unit, unit_price, category, manufacturer, supplier, alert_quantity)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', item)
    
    # システム設定
    configs = [
        ('inventory_periods', '["2025-03-31", "2025-09-30"]', '棚卸実施日（年2回、3月と9月末日）'),
        ('default_categories', '["原材料", "機械部品", "電子部品", "完成品", "その他"]', 'デフォルトカテゴリー一覧'),
        ('default_units', '["個", "kg", "g", "L", "mL", "m", "cm", "セット", "箱", "本"]', 'デフォルト単位一覧'),
    ]
    
    for config in configs:
        cursor.execute('''
        INSERT OR IGNORE INTO system_configs (config_key, config_value, description)
        VALUES (?, ?, ?)
        ''', config)
    
    conn.commit()
    conn.close()
    print("データベースが正常に作成されました")

if __name__ == '__main__':
    create_database()