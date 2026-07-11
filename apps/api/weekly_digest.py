from datetime import datetime, timedelta


def build_weekly_digest() -> dict[str, object]:
    today = datetime.utcnow().date()
    start = today - timedelta(days=6)
    return {
        "period": f"{start} ～ {today}",
        "themes": [
            "雨天時の安全確認",
            "近隣対応テンプレート",
            "施工進捗の記録要点",
        ],
        "summary": "検索数の多いテーマを中心に、既存文書の不足箇所を整理しました。",
    }
