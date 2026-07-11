from pathlib import Path
import sys

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apps.api.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_daily_report_normalizes_input():
    response = client.post(
        "/api/daily-reports",
        json={
            "siteName": "東海第3工区",
            "date": "2026-07-10",
            "rawText": "本日、土工とコンクリート打設を実施。作業員8名。進捗は順調。課題は雨で一部停止。",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["summary"]["workItems"] == ["土工", "コンクリート打設"]
    assert body["summary"]["personnelCount"] == 8
    assert body["status"] == "draft"
