#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
アプリケーション設定
環境変数で設定を管理し、メンテナンスフリーを実現
"""

import os
from pathlib import Path

# プロジェクトルート
BASE_DIR = Path(__file__).parent.absolute()

class Config:
    """基本設定"""

    # Flask基本設定
    SECRET_KEY = os.environ.get('SECRET_KEY', 'inventory-management-secret-key-2025-dev-only')

    # データベース設定
    DB_PATH = os.environ.get('DB_PATH', str(BASE_DIR / 'instance' / 'database' / 'app.db'))
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{DB_PATH}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_timeout': 20,
        'pool_recycle': -1,
        'pool_pre_ping': True,
        'connect_args': {
            'check_same_thread': False,
            'timeout': 30
        }
    }

    # CORS設定（カンマ区切りで複数指定可能）
    CORS_ORIGINS = os.environ.get(
        'CORS_ORIGINS',
        'http://localhost:5001,http://127.0.0.1:5001'
    ).split(',')

    # サーバー設定
    HOST = os.environ.get('HOST', '0.0.0.0')
    PORT = int(os.environ.get('PORT', 5001))
    DEBUG = os.environ.get('DEBUG', 'True').lower() == 'true'

    # ログ設定
    LOG_DIR = BASE_DIR / 'logs'
    LOG_MAX_BYTES = 10 * 1024 * 1024  # 10MB
    LOG_BACKUP_COUNT = 10


class ProductionConfig(Config):
    """本番環境設定"""
    DEBUG = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        **Config.SQLALCHEMY_ENGINE_OPTIONS,
        'echo': False  # SQLクエリログを無効化
    }


class DevelopmentConfig(Config):
    """開発環境設定"""
    DEBUG = True
    SQLALCHEMY_ENGINE_OPTIONS = {
        **Config.SQLALCHEMY_ENGINE_OPTIONS,
        'echo': True  # SQLクエリログを有効化
    }


# 環境に応じた設定選択
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}

def get_config(env=None):
    """設定取得"""
    if env is None:
        env = os.environ.get('FLASK_ENV', 'development')
    return config.get(env, config['default'])
