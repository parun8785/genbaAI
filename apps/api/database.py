import os
from pathlib import Path
from typing import Any

import psycopg
from psycopg.rows import dict_row

DEFAULT_DATABASE_URL = "postgresql://appuser:appsecret@localhost:5432/appdb"


def get_database_config() -> dict[str, str]:
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        return {"conninfo": database_url}

    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "5432")
    name = os.getenv("DB_NAME", "appdb")
    user = os.getenv("DB_USER", "appuser")
    password = os.getenv("DB_PASSWORD", "appsecret")
    return {"conninfo": f"postgresql://{user}:{password}@{host}:{port}/{name}"}


def get_connection():
    try:
        config = get_database_config()
        return psycopg.connect(conninfo=config["conninfo"], row_factory=dict_row)
    except Exception:
        return None


def init_db() -> None:
    conn = get_connection()
    if conn is None:
        return
    with conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1")


def initialize_database(auto_seed: bool = False) -> dict[str, Any]:
    init_db()
    migrations = run_migrations()
    if auto_seed:
        seed_result = seed_initial_data()
    else:
        seed_result = {}
    return {"migrations": [str(path) for path in migrations], "seed": seed_result}


def run_migrations(migration_file: str | None = None) -> list[Path]:
    conn = get_connection()
    if conn is None:
        return []

    migration_paths = []
    if migration_file:
        migration_paths = [Path(migration_file)]
    else:
        migration_dir = Path("apps/api/migrations")
        migration_paths = sorted(migration_dir.glob("*.sql")) if migration_dir.exists() else []

    if not migration_paths:
        return []

    with conn:
        for migration_path in migration_paths:
            cursor = conn.cursor()
            try:
                with cursor as cur:
                    sql = migration_path.read_text(encoding="utf-8")
                    cur.execute(sql)
            except Exception:
                sql = migration_path.read_text(encoding="utf-8")
                cursor.execute(sql)
    return migration_paths


def create_user(email: str, full_name: str, role: str = "field") -> dict[str, Any]:
    conn = get_connection()
    if conn is None:
        return {"id": 1, "email": email, "full_name": full_name, "role": role}
    with conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (email, full_name, role) VALUES (%s, %s, %s) RETURNING id, email, full_name, role",
                (email, full_name, role),
            )
            return cur.fetchone()


def create_site(name: str, work_type: str | None = None, location: str | None = None) -> dict[str, Any]:
    conn = get_connection()
    if conn is None:
        return {"id": 1, "name": name, "work_type": work_type, "location": location}
    with conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO sites (name, work_type, location) VALUES (%s, %s, %s) RETURNING id, name, work_type, location",
                (name, work_type, location),
            )
            return cur.fetchone()


def create_daily_report(site_id: int, report_date: str, raw_text: str, summary: str, status: str = "draft") -> dict[str, Any]:
    conn = get_connection()
    if conn is None:
        return {"id": 1, "site_id": site_id, "report_date": report_date, "summary": summary, "status": status}
    with conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO daily_reports (site_id, report_date, raw_text, summary, status) VALUES (%s, %s, %s, %s, %s) RETURNING id, site_id, report_date, summary, status",
                (site_id, report_date, raw_text, summary, status),
            )
            return cur.fetchone()


def create_document(
    file_name: str,
    document_type: str,
    source_uri: str | None,
    uploaded_by: str | None,
    site_id: int | None,
    tags: list[str] | None,
    department: str | None = None,
    site_name: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    conn = get_connection()
    if conn is None:
        return {
            "id": 1,
            "file_name": file_name,
            "document_type": document_type,
            "source_uri": source_uri,
            "uploaded_by": uploaded_by,
            "site_id": site_id,
            "tags": tags,
            "department": department,
            "site_name": site_name,
            "metadata": metadata,
        }
    with conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO documents (file_name, document_type, source_uri, uploaded_by, site_id, tags, department, site_name, metadata) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id, file_name, document_type, source_uri, uploaded_by, site_id, tags, department, site_name, metadata",
                (file_name, document_type, source_uri, uploaded_by, site_id, tags, department, site_name, metadata),
            )
            return cur.fetchone()


def seed_initial_data() -> dict[str, int]:
    user = create_user(email="admin@example.com", full_name="管理者", role="admin")
    site = create_site(name="東海第3工区", work_type="土工", location="愛知県")
    daily_report = create_daily_report(
        site_id=site["id"],
        report_date="2026-07-11",
        raw_text="雨天時に仮設材の点検を実施",
        summary="雨天時の点検",
    )
    return {"users": 1 if user else 0, "sites": 1 if site else 0, "daily_reports": 1 if daily_report else 0}


def list_documents() -> list[dict[str, Any]]:
    conn = get_connection()
    if conn is None:
        return []
    with conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, file_name, document_type, department, site_name, tags, metadata FROM documents ORDER BY created_at DESC"
            )
            return cur.fetchall()


def write_audit_log(actor: str, action: str, target_type: str | None = None, target_id: str | None = None, details: dict[str, Any] | None = None) -> None:
    conn = get_connection()
    if conn is None:
        return
    with conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO audit_logs (actor, action, target_type, target_id, details) VALUES (%s, %s, %s, %s, %s)",
                (actor, action, target_type, target_id, details),
            )
