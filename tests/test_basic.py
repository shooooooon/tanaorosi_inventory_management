# tests/test_basic.py
import pytest
from src.main import create_app
from src.models.inventory import db

@pytest.fixture
def app():
    app = create_app()
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    })

    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def test_health_check(client):
    """ヘルスチェックエンドポイントのテスト"""
    response = client.get('/api/health')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'healthy'

def test_items_api_creation(client):
    """品目API基本テスト（作成）"""
    # First, create a category if needed, or ensure one exists.
    # For simplicity, we assume the category can be created on the fly or is not strictly required for the item.

    # Item creation test
    response = client.post('/api/items', json={
        'item_code': 'TEST001',
        'item_name': 'テスト品目',
        'unit': '個',
        'unit_price': 100,
        'category': 'テスト'
    })

    assert response.status_code == 201
    data = response.get_json()
    assert data['success'] == True
    assert data['item']['item_code'] == 'TEST001'

    # Test duplicate creation
    response = client.post('/api/items', json={
        'item_code': 'TEST001',
        'item_name': 'テスト品目',
        'unit': '個',
        'unit_price': 100,
        'category': 'テスト'
    })
    assert response.status_code == 400 # Bad Request for duplicate
