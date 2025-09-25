#!/usr/bin/env python3
"""
改善版在庫管理システム - 初期データ投入スクリプト
"""

import os
import sys
from datetime import datetime, date
from flask import Flask
from models.inventory import db, Item, InventoryRecord

# アプリケーション作成
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///inventory.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

def init_database():
    """データベースの初期化"""
    print("データベースを初期化しています...")
    
    # テーブル作成
    db.create_all()
    print("テーブルを作成しました")

def create_sample_items():
    """サンプル品目データの作成"""
    print("サンプル品目データを作成しています...")
    
    sample_items = [
        # 電子部品
        {
            'item_code': 'ELE001',
            'item_name': 'LED電球 60W相当',
            'unit': '個',
            'unit_price': 800,
            'category': '電子部品',
            'manufacturer': 'パナソニック',
            'supplier': '電材商事'
        },
        {
            'item_code': 'ELE002',
            'item_name': 'USB-Cケーブル 1m',
            'unit': '本',
            'unit_price': 1200,
            'category': '電子部品',
            'manufacturer': 'エレコム',
            'supplier': '電材商事'
        },
        {
            'item_code': 'ELE003',
            'item_name': 'リチウム電池 CR2032',
            'unit': '個',
            'unit_price': 150,
            'category': '電子部品',
            'manufacturer': 'パナソニック',
            'supplier': '電材商事'
        },
        {
            'item_code': 'ELE004',
            'item_name': 'ACアダプター 12V 2A',
            'unit': '個',
            'unit_price': 2500,
            'category': '電子部品',
            'manufacturer': 'オムロン',
            'supplier': '電材商事'
        },
        {
            'item_code': 'ELE005',
            'item_name': 'LANケーブル Cat6 5m',
            'unit': '本',
            'unit_price': 800,
            'category': '電子部品',
            'manufacturer': 'サンワサプライ',
            'supplier': 'ネット商事'
        },
        
        # 事務用品
        {
            'item_code': 'OFF001',
            'item_name': 'A4コピー用紙 500枚',
            'unit': '冊',
            'unit_price': 450,
            'category': '事務用品',
            'manufacturer': 'コクヨ',
            'supplier': '文具センター'
        },
        {
            'item_code': 'OFF002',
            'item_name': 'ボールペン 黒 0.7mm',
            'unit': '本',
            'unit_price': 120,
            'category': '事務用品',
            'manufacturer': 'パイロット',
            'supplier': '文具センター'
        },
        {
            'item_code': 'OFF003',
            'item_name': 'クリアファイル A4 20ポケット',
            'unit': '冊',
            'unit_price': 280,
            'category': '事務用品',
            'manufacturer': 'コクヨ',
            'supplier': '文具センター'
        },
        {
            'item_code': 'OFF004',
            'item_name': 'ホッチキス針 No.10',
            'unit': '箱',
            'unit_price': 180,
            'category': '事務用品',
            'manufacturer': 'マックス',
            'supplier': '文具センター'
        },
        {
            'item_code': 'OFF005',
            'item_name': 'マーカーペン 蛍光黄',
            'unit': '本',
            'unit_price': 150,
            'category': '事務用品',
            'manufacturer': 'ゼブラ',
            'supplier': '文具センター'
        },
        
        # 工具
        {
            'item_code': 'TOO001',
            'item_name': 'プラスドライバー #2',
            'unit': '本',
            'unit_price': 680,
            'category': '工具',
            'manufacturer': 'ベッセル',
            'supplier': '工具商会'
        },
        {
            'item_code': 'TOO002',
            'item_name': 'マイナスドライバー 6mm',
            'unit': '本',
            'unit_price': 650,
            'category': '工具',
            'manufacturer': 'ベッセル',
            'supplier': '工具商会'
        },
        {
            'item_code': 'TOO003',
            'item_name': 'ペンチ 150mm',
            'unit': '本',
            'unit_price': 1200,
            'category': '工具',
            'manufacturer': 'フジ矢',
            'supplier': '工具商会'
        },
        {
            'item_code': 'TOO004',
            'item_name': 'カッターナイフ 大型',
            'unit': '本',
            'unit_price': 380,
            'category': '工具',
            'manufacturer': 'オルファ',
            'supplier': '工具商会'
        },
        {
            'item_code': 'TOO005',
            'item_name': 'メジャー 5m',
            'unit': '本',
            'unit_price': 850,
            'category': '工具',
            'manufacturer': 'タジマ',
            'supplier': '工具商会'
        },
        
        # 消耗品
        {
            'item_code': 'CON001',
            'item_name': 'アルコール除菌シート 80枚',
            'unit': 'パック',
            'unit_price': 320,
            'category': '消耗品',
            'manufacturer': 'エリエール',
            'supplier': '日用品商事'
        },
        {
            'item_code': 'CON002',
            'item_name': 'ティッシュペーパー 5箱',
            'unit': 'パック',
            'unit_price': 480,
            'category': '消耗品',
            'manufacturer': 'ネピア',
            'supplier': '日用品商事'
        },
        {
            'item_code': 'CON003',
            'item_name': 'ゴミ袋 45L 半透明 50枚',
            'unit': '箱',
            'unit_price': 680,
            'category': '消耗品',
            'manufacturer': 'ジャパックス',
            'supplier': '日用品商事'
        },
        {
            'item_code': 'CON004',
            'item_name': 'マスク 不織布 50枚',
            'unit': '箱',
            'unit_price': 580,
            'category': '消耗品',
            'manufacturer': 'ユニチャーム',
            'supplier': '日用品商事'
        },
        {
            'item_code': 'CON005',
            'item_name': '手指消毒液 500ml',
            'unit': '本',
            'unit_price': 750,
            'category': '消耗品',
            'manufacturer': '花王',
            'supplier': '日用品商事'
        }
    ]
    
    created_count = 0
    for item_data in sample_items:
        # 新規作成時は既存チェックをスキップ
        
        # 新規作成
        item = Item(
            item_code=item_data['item_code'],
            item_name=item_data['item_name'],
            unit=item_data['unit'],
            unit_price=item_data['unit_price'],
            category=item_data['category'],
            manufacturer=item_data.get('manufacturer'),
            supplier=item_data.get('supplier')
        )
        
        db.session.add(item)
        created_count += 1
        print(f"  + {item_data['item_code']} - {item_data['item_name']}")
    
    db.session.commit()
    print(f"{created_count}件の品目データを作成しました")

def create_sample_inventory_records():
    """サンプル棚卸記録の作成"""
    print("サンプル棚卸記録を作成しています...")
    
    # 今日の日付
    today = date.today()
    
    sample_records = [
        # 電子部品の棚卸記録
        {'item_code': 'ELE001', 'quantity': 25, 'inventory_date': today},
        {'item_code': 'ELE002', 'quantity': 15, 'inventory_date': today},
        {'item_code': 'ELE003', 'quantity': 100, 'inventory_date': today},
        {'item_code': 'ELE004', 'quantity': 8, 'inventory_date': today},
        {'item_code': 'ELE005', 'quantity': 12, 'inventory_date': today},
        
        # 事務用品の棚卸記録
        {'item_code': 'OFF001', 'quantity': 50, 'inventory_date': today},
        {'item_code': 'OFF002', 'quantity': 200, 'inventory_date': today},
        {'item_code': 'OFF003', 'quantity': 30, 'inventory_date': today},
        {'item_code': 'OFF004', 'quantity': 20, 'inventory_date': today},
        {'item_code': 'OFF005', 'quantity': 45, 'inventory_date': today},
        
        # 工具の棚卸記録
        {'item_code': 'TOO001', 'quantity': 5, 'inventory_date': today},
        {'item_code': 'TOO002', 'quantity': 3, 'inventory_date': today},
        {'item_code': 'TOO003', 'quantity': 2, 'inventory_date': today},
        {'item_code': 'TOO004', 'quantity': 8, 'inventory_date': today},
        {'item_code': 'TOO005', 'quantity': 4, 'inventory_date': today},
        
        # 消耗品の棚卸記録
        {'item_code': 'CON001', 'quantity': 35, 'inventory_date': today},
        {'item_code': 'CON002', 'quantity': 20, 'inventory_date': today},
        {'item_code': 'CON003', 'quantity': 15, 'inventory_date': today},
        {'item_code': 'CON004', 'quantity': 25, 'inventory_date': today},
        {'item_code': 'CON005', 'quantity': 18, 'inventory_date': today}
    ]
    
    created_count = 0
    for record_data in sample_records:
        # 品目を取得
        item = Item.query.filter_by(item_code=record_data['item_code']).first()
        if not item:
            print(f"  - 品目 {record_data['item_code']} が見つかりません")
            continue
        
        # 既存記録チェック
        existing_record = InventoryRecord.query.filter_by(
            item_code=record_data['item_code'],
            inventory_date=record_data['inventory_date']
        ).first()
        
        if existing_record:
            print(f"  - {record_data['item_code']} の記録は既に存在します")
            continue
        
        # 新規作成
        total_amount = record_data['quantity'] * item.unit_price
        record = InventoryRecord(
            inventory_date=record_data['inventory_date'],
            item_code=record_data['item_code'],
            quantity=record_data['quantity'],
            unit_price=item.unit_price,
            total_amount=total_amount
        )
        
        db.session.add(record)
        created_count += 1
        print(f"  + {record_data['item_code']} - 数量: {record_data['quantity']}")
    
    db.session.commit()
    print(f"{created_count}件の棚卸記録を作成しました")

def main():
    """メイン処理"""
    print("=" * 50)
    print("改善版在庫管理システム - 初期データ投入")
    print("=" * 50)
    
    with app.app_context():
        try:
            # データベース初期化
            init_database()
            
            # サンプルデータ作成
            create_sample_items()
            create_sample_inventory_records()
            
            print("\n" + "=" * 50)
            print("✅ 初期データの投入が完了しました！")
            print("=" * 50)
            
            # 統計情報表示
            item_count = Item.query.count()
            record_count = InventoryRecord.query.count()
            category_count = db.session.query(Item.category).distinct().count()
            
            print(f"\n📊 データベース統計:")
            print(f"  - 品目数: {item_count}")
            print(f"  - 棚卸記録数: {record_count}")
            print(f"  - カテゴリー数: {category_count}")
            
        except Exception as e:
            print(f"\nエラーが発生しました: {e}")
            sys.exit(1)

if __name__ == '__main__':
    main()

