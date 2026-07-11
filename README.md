# 現場AI ナレッジプラットフォーム

## 概要
このプロジェクトは、土木・建築・解体・水道など現場作業を主体とする企業向けに、日報整理、非構造化文書のナレッジ化、AIチャット検索を提供するプラットフォームの初期スキャフォールディングです。

## 主要構成
- API: FastAPI
- Web: Next.js + TypeScript
- DB: PostgreSQL + pgvector
- Infra: Docker Compose / future Azure deployment

## 起動方法
1. `python -m pip install -r apps/api/requirements.txt`
2. `npm install --workspaces`
3. `uvicorn apps.api.main:app --reload --port 8000`
4. `npm run dev --workspace apps/web`

## データベース
- `python apps/api/seed.py`
- `python -c "from apps.api.database import run_migrations; print(run_migrations())"`

## API 起動
- `uvicorn apps.api.main:app --reload`
- 本番運用では `.env` で `DATABASE_URL` または `DB_HOST/DB_PORT/DB_NAME/DB_USER/DB_PASSWORD` を設定してください。
- `AUTO_SEED_DATA=true` を設定すると起動時に初期データを投入します。

## OCR 環境構築
- Windows では Tesseract OCR をインストールしてください: https://github.com/tesseract-ocr/tesseract
- インストール後、`C:\Program Files\Tesseract-OCR\tesseract.exe` が存在することを確認してください。
- `.env` に `TESSERACT_CMD=/c/Program Files/Tesseract-OCR/tesseract.exe` を設定すると、画像 OCR が有効になります。
- 画像アップロード時に OCR が自動で試行されます。

## テスト
- `pytest apps/api/tests -q`
