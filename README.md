# 📦 棚卸管理システム v2.0

**Excelライクな直感操作の在庫管理Webアプリケーション**

![Status](https://img.shields.io/badge/Status-Production%20Ready-green)
![Architecture](https://img.shields.io/badge/Architecture-Refactored-blue)
![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Flask](https://img.shields.io/badge/Flask-3.1.1-green)

## ⚡ クイックスタート

```bash
# 起動（3ステップ）
cd inventory_local_setup_v2
source venv/Scripts/activate    # Windows: .\venv\Scripts\activate
python src/main.py

# アクセス: http://localhost:5001
```

## 📋 主要機能

- ✅ **品目管理**: 登録・編集・削除・リアルタイム検索
- ✅ **棚卸入力**: オートコンプリート機能付き
- ✅ **カテゴリー管理**: 分類・使用状況確認
- ✅ **レポート**: PDF出力・CSV エクスポート
- ✅ **ダッシュボード**: 進捗・統計の可視化

## 🏗️ 技術スタック

| 項目 | 技術 | 備考 |
|------|------|------|
| **Backend** | Flask + SQLAlchemy | モジュール化アーキテクチャ |
| **Database** | SQLite | メンテナンスフリー |
| **Frontend** | Vanilla JS (ES6) | モジュール分割済み |
| **UI** | CSS3 + Responsive | 印刷最適化対応 |
| **Server** | Flask Dev / Waitress | 本番・開発切り替え |

## 📊 プロジェクト状態

### ✅ 完了済み改善 (by Gemini + Claude)
- **安定性向上**: グレースフルシャットダウン、ログ機能
- **フロントエンド修復**: 2000行のapp.js → モジュール分割  
- **バックエンドリファクタリング**: items.py → 4モジュール分割
- **エラーハンドリング統一**: 全エンドポイントでSQLAlchemy対応

### 📈 システム品質
- **コード行数削減**: 巨大ファイル → 適切サイズ分割
- **保守性向上**: 単一責任原則適用
- **拡張性**: 新機能追加が容易
- **安定性**: 本番運用レベル到達

## 📖 ドキュメント

| ファイル | 内容 | 対象 |
|----------|------|------|
| **[AI_GUIDE.md](AI_GUIDE.md)** | 🤖 AI開発者向け完全ガイド | AI/開発者 |
| **[CLAUDE.md](CLAUDE.md)** | 📋 詳細技術仕様書 | 技術者 |
| **[GEMINI_CHANGELOG.md](GEMINI_CHANGELOG.md)** | 🔄 修正履歴 | 全員 |

## 🚀 開発・拡張

### 推奨開発フロー
```bash
# 1. 環境確認
python --version  # 3.8+
pip list          # 依存関係確認

# 2. 開発開始
python src/main.py  # 開発サーバー起動

# 3. API テスト
curl http://localhost:5001/api/health

# 4. フロントエンド確認
# http://localhost:5001 でブラウザ動作確認
```

### 拡張ポイント
- **認証システム**: Flask-Login追加
- **データベース移行**: PostgreSQL/MySQL対応
- **API認証**: JWT実装
- **通知機能**: WebSocket導入
- **監視**: ログ分析・メトリクス

## 🔧 トラブルシューティング

| 問題 | 解決法 |
|------|--------|
| **起動エラー** | `pip install -r requirements.txt` |
| **DB エラー** | `rm instance/database/app.db` で初期化 |
| **ポート競合** | `src/main.py` でポート変更 (5001→5002) |
| **詳細ログ** | `tail -f logs/app.log` |

## ⚠️ 重要：AI作業者向け必読事項

### 📝 **作業ログ記録義務**
**このプロジェクトで編集・作業を行うすべてのAIは、必ずCLAUDE.mdに作業ログを記録すること**

- **対象**: コード編集・設定変更・バグ修正・機能追加・リファクタリング
- **形式**: [AI_GUIDE.md](AI_GUIDE.md) の「作業ログ記録義務」セクション参照
- **目的**: プロジェクトの継続性・品質・変更履歴の保証

## 📞 サポート

- 🤖 **AI開発者**: [AI_GUIDE.md](AI_GUIDE.md) を参照
- 👨‍💻 **技術者**: [CLAUDE.md](CLAUDE.md) の技術仕様を確認
- 📝 **改善履歴**: [GEMINI_CHANGELOG.md](GEMINI_CHANGELOG.md) で変更点を確認

---

**Status**: 本番運用可能 | **Last Updated**: 2025/09/12 | **Version**: 2.0