# 🤖 AI開発者向けプロジェクトガイド

## 📋 プロジェクト概要

**棚卸管理システム v2.0** - Flask + SQLite + モジュール化アーキテクチャ

- **目的**: Excelライクな直感操作の在庫管理Webアプリ
- **技術**: Flask, SQLAlchemy, Vanilla JS (ES6モジュール), SQLite
- **状態**: 本番運用可能、リファクタリング完了済み

---

## 🚀 即座起動コマンド

```bash
# 1. プロジェクトディレクトリに移動
cd inventory_local_setup_v2

# 2. 仮想環境アクティベート (Windows)
.\venv\Scripts\activate
# または (Git Bash)
source venv/Scripts/activate

# 3. アプリケーション起動
python src/main.py

# 4. ブラウザで確認
# http://localhost:5001
```

**起動確認**: `GET http://localhost:5001/api/health` が200レスポンスを返せば成功

---

## 🏗️ アーキテクチャ理解

### ディレクトリ構造
```
inventory_local_setup_v2/
├── src/
│   ├── main.py                 # Flask アプリケーションエントリーポイント
│   ├── models/
│   │   └── inventory.py        # SQLAlchemy データモデル
│   ├── routes/                 # API エンドポイント (Blueprint)
│   │   ├── items.py           # 品目管理 (リファクタリング済み)
│   │   ├── items/             # 品目管理モジュール分割
│   │   │   ├── __init__.py    # Blueprint統合
│   │   │   ├── crud.py        # CRUD操作
│   │   │   ├── search.py      # 検索機能
│   │   │   └── categories.py  # カテゴリー管理
│   │   ├── inventory.py       # 棚卸記録管理
│   │   ├── reports.py         # レポート機能
│   │   └── user.py           # ユーザー管理
│   └── static/               # フロントエンド
│       ├── index.html        # メインHTML
│       ├── styles.css        # スタイル
│       └── js/               # JavaScript (ES6モジュール)
│           ├── core/         # コア機能
│           ├── modules/      # 機能別モジュール
│           └── utils/        # ユーティリティ
├── database/
│   └── app.db               # SQLite データベース
├── logs/
│   └── app.log             # アプリケーションログ
├── requirements.txt         # Python 依存関係
├── CLAUDE.md               # 技術仕様書
├── GEMINI_CHANGELOG.md     # Gemini修正履歴
└── AI_GUIDE.md            # このファイル
```

### データベース設計
```sql
-- 主要テーブル
items              # 品目マスター
├── id (PK)
├── item_code      # 品目コード (12桁)
├── item_name      # 品目名
├── category       # カテゴリー
├── unit          # 単位
├── unit_price    # 単価
└── timestamps

inventory_records  # 棚卸記録
├── id (PK)
├── item_id (FK → items)
├── quantity      # 数量
├── inventory_date
└── timestamps

system_config     # システム設定
└── 設定情報
```

---

## 🔧 開発時の重要ポイント

### 1. **Flask設定** (`src/main.py`)
```python
# 開発モード: Flask開発サーバー (デバッグ有効)
# 本番モード: Waitress WSGI サーバー
# 環境変数 FLASK_ENV=production で切り替え

# データベース: SQLite (instance/database/app.db)
# ログ: logs/app.log (RotatingFileHandler)
```

### 2. **API構造** (RESTful設計)
```python
# 品目管理
GET    /api/items                    # 一覧取得 (検索・ページネーション)
POST   /api/items                    # 新規作成
GET    /api/items/{id}               # 単体取得
PUT    /api/items/{id}               # 更新
DELETE /api/items/{id}               # 削除
GET    /api/items/search?q={query}   # リアルタイム検索

# カテゴリー管理  
GET    /api/items/categories         # カテゴリー一覧
POST   /api/items/categories         # カテゴリー追加
DELETE /api/items/categories/{name}  # カテゴリー削除
PUT    /api/items/categories/{name}  # カテゴリー名変更

# 棚卸管理
GET    /api/inventory               # 棚卸記録一覧
POST   /api/inventory               # 棚卸記録追加
DELETE /api/inventory/{id}          # 棚卸記録削除

# レポート
GET    /api/reports/summary         # 集計データ
GET    /api/reports/export          # CSV エクスポート

# システム
GET    /api/health                  # ヘルスチェック
```

### 3. **フロントエンド構造** (ES6モジュール)
```javascript
// モジュール構成
js/core/
├── api-client.js      # API通信基盤
├── notification.js    # 通知システム
└── event-manager.js   # イベント管理

js/modules/
├── dashboard.js       # ダッシュボード
├── items.js          # 品目管理画面
├── inventory.js      # 棚卸入力画面
├── reports.js        # レポート画面
└── categories.js     # カテゴリー管理

js/utils/
├── modal.js          # モーダルダイアログ
└── dom-helpers.js    # DOM操作ヘルパー
```

---

## 🔍 トラブルシューティング

### よくある問題と解決法

#### 1. **起動エラー**
```bash
# ImportError: cannot import name 'items_bp'
# → 解決済み：リファクタリング完了、正常動作確認済み

# UnicodeEncodeError (絵文字問題)
# → 解決済み：絵文字を通常文字に変更済み ([START], [OK], [ERROR])

# ModuleNotFoundError
pip install -r requirements.txt

# データベース初期化エラー
rm instance/database/app.db
python src/init_data.py  # もしくは自動初期化される
```

#### 2. **動作確認コマンド**
```bash
# API動作確認
curl -s http://localhost:5001/api/health | python -m json.tool
curl -s http://localhost:5001/api/items?per_page=5 | python -m json.tool

# データベース状態確認
python -c "
from src.models.inventory import db, Item
print(f'品目数: {Item.query.count()}件')
"

# ログ確認
tail -f logs/app.log
```

#### 3. **パフォーマンス確認**
- **レスポンス速度**: 通常のAPI < 100ms
- **データベース**: SQLite、数万件までスケール可能
- **メモリ使用量**: 通常 50-100MB

---

## 🧪 テスト手順

### 基本動作テスト
```bash
# 1. アプリケーション起動
python src/main.py

# 2. ヘルスチェック
curl http://localhost:5001/api/health

# 3. 主要機能テスト
# 品目一覧
curl "http://localhost:5001/api/items"

# 検索機能  
curl "http://localhost:5001/api/items/search?q=test"

# カテゴリー一覧
curl "http://localhost:5001/api/items/categories"

# 4. フロントエンド動作確認
# ブラウザで http://localhost:5001 にアクセス
# - ダッシュボード表示
# - 品目管理機能
# - 検索・フィルタ機能
# - カテゴリー管理
```

### 自動テスト実行
```bash
# pytest テストがあれば
pytest tests/

# または基本テスト
python tests/test_basic.py
```

---

## 📝 開発時の注意事項

### 1. **コーディング規約**
- **Python**: PEP 8 準拠、型ヒント推奨
- **JavaScript**: ES6+、モジュール化
- **API**: RESTful、一貫したレスポンス形式
- **エラーハンドリング**: 統一されたSQLAlchemyエラー処理

### 2. **データベース操作**
```python
# 常にトランザクション管理
try:
    db.session.add(item)
    db.session.commit()
    return success_response()
except SQLAlchemyError as e:
    db.session.rollback()
    current_app.logger.error(f"DB Error: {str(e)}")
    return error_response()
```

### 3. **新機能追加時**
- モジュール単位で分割（単一責任原則）
- 既存のエラーハンドリングパターンを踏襲
- APIエンドポイントの一貫性維持
- フロントエンドはES6モジュールとして実装

### 4. **セキュリティ考慮**
- SQLインジェクション: SQLAlchemy ORM使用で対策済み
- XSS対策: 入力値エスケープ
- CSRF対策: 必要に応じてFlask-WTF導入
- 認証: 現在は未実装、必要に応じて追加

---

## 🎯 拡張ポイント

### 即座に追加可能な機能
1. **認証システム**: Flask-Login使用
2. **API認証**: JWT トークン
3. **データバックアップ**: SQLite → JSON/CSV
4. **通知機能**: WebSocket
5. **印刷機能**: PDF生成
6. **データインポート**: Excel/CSV読み込み

### アーキテクチャ拡張
1. **マイクロサービス化**: 各モジュールを独立サービス化
2. **データベース移行**: PostgreSQL/MySQL対応  
3. **キャッシュ**: Redis導入
4. **非同期処理**: Celery導入
5. **API文書**: Swagger/OpenAPI
6. **監視**: Prometheus/Grafana

---

## 📚 参考資料

- **技術仕様**: `CLAUDE.md` - 詳細な技術仕様書
- **修正履歴**: `GEMINI_CHANGELOG.md` - Geminiによる改善履歴  
- **API仕様**: ソースコード内のdocstring
- **データベース**: `src/models/inventory.py`
- **設定**: `src/main.py` の config セクション

---

## ⚡ クイックリファレンス

```bash
# プロジェクト起動（3秒）
cd inventory_local_setup_v2 && source venv/Scripts/activate && python src/main.py

# API テスト（1行）
curl -s http://localhost:5001/api/health && echo " - OK"

# 新機能開発開始
# 1. src/routes/ にモジュール追加
# 2. src/main.py でBlueprint登録  
# 3. static/js/modules/ にフロントエンド追加

# デバッグ情報
tail -f logs/app.log | grep ERROR
```

**このガイドにより、AIは5分以内にプロジェクト全体を理解し、即座に開発・修正作業を開始できます。**

---

## ⚠️ 重要：作業ログ記録義務

### 📝 **必須作業ログルール**

**すべてのAIは、このプロジェクトで編集・作業を行う際に必ずログを残すこと**

#### 記録対象作業
- ✅ **コード編集**: ファイル変更・新規作成・削除
- ✅ **設定変更**: 依存関係・設定ファイル修正
- ✅ **構造変更**: ディレクトリ構成・アーキテクチャ修正
- ✅ **バグ修正**: 問題解決・エラー対応
- ✅ **機能追加**: 新機能実装・拡張
- ✅ **リファクタリング**: コード整理・最適化

#### 記録場所と形式
```markdown
# CLAUDE.md の末尾に追記
---
## 🤖 [AI名] による作業ログ - [日付]

### 実施作業概要
[作業内容の概要を1-2行で説明]

### 🔧 変更内容
- **ファイル**: 変更したファイル名
- **内容**: 具体的な変更内容
- **理由**: 変更理由・目的

### ✅ 動作確認
- **テスト項目**: 確認した機能
- **結果**: 正常動作確認済み/エラー詳細

### 📋 影響範囲
- **影響するファイル**: 関連ファイルリスト
- **注意事項**: 次の作業者への申し送り

### 🎯 作業結果
- **達成目標**: 実現した機能・解決した問題
- **残課題**: 未完了項目（あれば）
```

#### 記録例
```markdown
---
## 🤖 Claude による作業ログ - 2025/09/12

### 実施作業概要
items.pyのモジュール分割リファクタリングを完了

### 🔧 変更内容  
- **ファイル**: src/routes/items/ (新規ディレクトリ作成)
- **内容**: CRUD・検索・カテゴリー管理を個別モジュールに分割
- **理由**: 257行の巨大ファイルを保守可能な構造に改善

### ✅ 動作確認
- **テスト項目**: 全APIエンドポイント動作確認
- **結果**: 正常動作確認済み

### 📋 影響範囲
- **影響するファイル**: src/routes/items.py, main.py
- **注意事項**: 既存APIエンドポイントの互換性維持

### 🎯 作業結果
- **達成目標**: モジュール化により保守性向上
- **残課題**: なし
```

#### 🚨 **ログ記録を怠った場合**
- プロジェクトの継続性に支障
- 変更履歴の追跡不可能
- 他のAIが作業継続困難
- **必ず記録すること**

#### 📍 **記録タイミング**
1. **作業開始時**: 作業計画をTodoWriteで管理
2. **作業完了時**: CLAUDE.mdに詳細ログ記録
3. **重要な変更**: 即座に記録
4. **エラー発生**: 問題と解決方法を記録

**この記録義務により、プロジェクトの品質と継続性を保証します。**