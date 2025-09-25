#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
改善版棚卸システム - メインアプリケーション
"""

from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
import os
import sys
from pathlib import Path
import signal
import atexit
import logging
from logging.handlers import RotatingFileHandler

# プロジェクトルートをPythonパスに追加
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# モデルとルートのインポート
from src.models.inventory import db, init_default_data
from src.routes.items import items_bp
from src.routes.inventory import inventory_bp
from src.routes.reports import reports_bp
from src.routes.user import user_bp

def cleanup_handler(signum=None, frame=None):
    """グレースフルシャットダウン処理"""
    print("[STOP] サーバーを安全に終了中...")
    try:
        # データベース接続の安全な切断
        db.session.close_all()
        db.engine.dispose()
        print("[OK] データベース接続を安全に切断しました")
    except Exception as e:
        print(f"[ERROR] DB切断エラー: {e}")

    print("[OK] サーバーが安全に終了しました")
    exit(0)

# シグナルハンドラーの登録
signal.signal(signal.SIGTERM, cleanup_handler)
signal.signal(signal.SIGINT, cleanup_handler)
atexit.register(cleanup_handler)

def setup_logging(app):
    """ログ設定"""
    if not app.debug:
        # ログディレクトリ作成
        if not os.path.exists('logs'):
            os.mkdir('logs')
        # ファイルログ
        file_handler = RotatingFileHandler(
            'logs/app.log',
            maxBytes=10240000,
            backupCount=10
        )
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)

        app.logger.setLevel(logging.INFO)
        app.logger.info('アプリケーション起動')

def create_app():
    """Flaskアプリケーションを作成"""
    app = Flask(__name__, static_folder='static')
    
    # 設定
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'inventory-management-secret-key-2025-dev-only')
    # プロジェクトルートの絶対パスでデータベースURIを設定
    db_path = project_root / 'instance' / 'database' / 'app.db'
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    # データベース設定の強化
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
        'pool_timeout': 20,
        'pool_recycle': -1,
        'pool_pre_ping': True,
        'echo': True,  # SQLクエリをログに出力
        'connect_args': {
            'check_same_thread': False,
            'timeout': 30  # SQLiteタイムアウト設定
        }
    }
    
    # 安全なCORS設定
    CORS(app, origins=[
      "http://localhost:5001",
      "http://127.0.0.1:5001",
      "http://192.168.11.15:5001"  # 環境に合わせて調整
    ])
    
    # データベース初期化
    db.init_app(app)
    
    # ブループリント登録
    app.register_blueprint(items_bp, url_prefix='/api')
    app.register_blueprint(inventory_bp, url_prefix='/api')
    app.register_blueprint(reports_bp, url_prefix='/api')
    app.register_blueprint(user_bp, url_prefix='/api')
    
    # データベースディレクトリの作成
    db_dir = Path(app.instance_path) / 'database'
    db_dir.mkdir(parents=True, exist_ok=True)
    
    # データベーステーブル作成と初期データ投入
    with app.app_context():
        try:
            # テーブル作成（存在しない場合のみ）
            db.create_all()
            
            # デバッグ用: 実際のDBファイルパスを確認
            db_path = app.config['SQLALCHEMY_DATABASE_URI']
            print(f"データベースURI: {db_path}")
            
            # 品目数を確認
            from src.models.inventory import Item
            item_count = Item.query.count()
            print(f"データベース接続確認: 品目数 {item_count} 件")
            
            # データが存在しない場合のみ、テストデータを作成
            if item_count == 0:
                print("データが見つかりません。テストデータを作成します...")
                
                # リサイクルシール・消火器部品のテストデータを作成
                test_items = [
                    ('0080009600106', 'リサイクルシール(小型類)', '枚', 460.0, 'リサイクルシール(非課税)', 'ﾘｻｲｸﾙ推進ｾﾝﾀｰ', 'ﾘｻｲｸﾙ推進ｾﾝﾀｰ'),
                    ('0080009600107', '新品用ﾘｻｲｸﾙｼｰﾙ(小型類)', '枚', 510.0, 'リサイクルシール(非課税)', 'ﾘｻｲｸﾙ推進ｾﾝﾀｰ', 'ﾘｻｲｸﾙ推進ｾﾝﾀｰ'),
                    ('0080009600108', 'リサイクルシール(大型類)', '枚', 3350.0, 'リサイクルシール(非課税)', 'ﾘｻｲｸﾙ推進ｾﾝﾀｰ', 'ﾘｻｲｸﾙ推進ｾﾝﾀｰ'),
                    ('0050205500002', '0002 排圧栓ｼｰﾙ　10入ＤＰ－１０Ｘ用', 'セット', 250.0, '消火器・部品', '初田製作所', '初田製作所'),
                    ('0050205500004', '0004 粉末流入防止板　5入', 'セット', 175.0, '消火器・部品', '初田製作所', '初田製作所'),
                    ('0060805500602', '0602 OKﾋﾟﾝ    5入', 'セット', 50.0, '消火器・部品', '宮田工業', '宮田工業'),
                    ('0070105500301', '0301　ﾛｯｸﾏｰｸ　５入', 'セット', 100.0, '消火器・部品', 'ヤマトプロテック', 'ヤマトプロテック'),
                ]
                
                try:
                    print(f"テストデータ {len(test_items)} 件を作成中...")
                    
                    for item_data in test_items:
                        item = Item(
                            item_code=item_data[0],
                            item_name=item_data[1], 
                            unit=item_data[2],
                            unit_price=item_data[3],
                            category=item_data[4],
                            manufacturer=item_data[5],
                            supplier=item_data[6]
                        )
                        db.session.add(item)
                    
                    db.session.commit()
                    final_count = Item.query.count()
                    print(f"テストデータ作成完了: {final_count} 件")
                        
                except Exception as create_error:
                    print(f"データ作成エラー: {create_error}")
                    db.session.rollback()
            else:
                print(f"既存データが見つかりました: {item_count} 件")
            
        except Exception as e:
            print(f"データベース初期化エラー: {str(e)}")
    
    # 静的ファイル配信（フロントエンド）
    @app.route('/')
    def index():
        """メインページ"""
        return send_from_directory(app.static_folder, 'index.html')
    
    @app.route('/<path:filename>')
    def static_files(filename):
        """静的ファイル配信"""
        return send_from_directory(app.static_folder, filename)
    
    @app.route('/debug/items')
    def debug_items():
        """診断用: 品目データを直接確認"""
        from src.models.inventory import Item
        try:
            items = Item.query.limit(5).all()
            result = []
            for item in items:
                result.append({
                    'item_code': item.item_code,
                    'item_name': item.item_name,
                    'category': item.category,
                    'unit_price': item.unit_price
                })
            return jsonify({
                'success': True,
                'total_count': Item.query.count(),
                'sample_items': result
            })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)})
    
    # ヘルスチェック
    @app.route('/api/health')
    def health_check():
        """ヘルスチェック"""
        return jsonify({
            'status': 'healthy',
            'message': '棚卸システムが正常に動作しています',
            'version': '2.0.0'
        }), 200
    
    # エラーハンドラー
    @app.errorhandler(404)
    def not_found(error):
        """404エラーハンドラー"""
        return jsonify({
            'success': False,
            'message': 'リソースが見つかりません'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """500エラーハンドラー"""
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'サーバー内部エラーが発生しました'
        }), 500
    
    # ロギング設定
    setup_logging(app)
    
    return app

if __name__ == '__main__':
    app = create_app()

    # 本番環境/開発環境でサーバーを切り替え
    if os.environ.get('FLASK_ENV') == 'production':
        try:
            import waitress
            print("[START] 本番サーバー(Waitress)で起動中...")
            waitress.serve(app, host='0.0.0.0', port=5001, threads=8)
        except ImportError:
            print("[ERROR] Waitressがインストールされていません。pip install waitressを実行してください")
            app.run(host='0.0.0.0', port=5001, debug=False)
    else:
        print("[DEV] 開発サーバーで起動中...")
        # 開発環境では明示的に許可されたホストのみアクセス可能
        dev_host = os.environ.get('DEV_HOST', '0.0.0.0')  # デフォルトは全ホスト許可
        print(f"[DEV] アクセス可能なホスト: {dev_host}")
        if dev_host == '0.0.0.0':
            print("[WARN] 全てのネットワークインターフェースでアクセス可能です。本番環境では環境変数 DEV_HOST=127.0.0.1 を設定してください。")
        app.run(host=dev_host, port=5001, debug=True, use_reloader=False)