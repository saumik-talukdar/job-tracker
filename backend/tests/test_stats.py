from datetime import UTC, date, datetime, timedelta

STATS = "/api/v1/stats"
APPS = "/api/v1/applications"


def future(days: int) -> str:
    return (datetime.now(UTC) + timedelta(days=days)).isoformat()


def set_status(client, headers, application_id: int, status: str) -> None:
    response = client.patch(
        f"{APPS}/{application_id}/status", json={"status": status}, headers=headers
    )
    assert response.status_code == 200


def test_summary_for_new_user_is_all_zero(client, auth_headers):
    body = client.get(f"{STATS}/summary", headers=auth_headers).json()
    assert body["total"] == 0
    assert body["response_rate"] == 0.0
    assert set(body["by_status"].values()) == {0}


def test_summary_counts_and_response_rate(client, auth_headers, make_application):
    make_application(company="A")
    for company, status in (("B", "interview"), ("C", "offer"), ("D", "rejected")):
        application = make_application(company=company)
        set_status(client, auth_headers, application["id"], status)
    body = client.get(f"{STATS}/summary", headers=auth_headers).json()
    assert body == {
        "total": 4,
        "by_status": {
            "applied": 1,
            "interview": 1,
            "offer": 1,
            "rejected": 1,
            "withdrawn": 0,
        },
        "response_rate": 75.0,
    }


def test_summary_ignores_other_users(
    client, auth_headers, other_user_headers, make_application
):
    make_application(headers=other_user_headers)
    body = client.get(f"{STATS}/summary", headers=auth_headers).json()
    assert body["total"] == 0


def test_monthly_groups_by_month_and_fills_gaps(client, auth_headers, make_application):
    today = date.today()
    previous_month = today.replace(day=1) - timedelta(days=1)
    make_application(company="A")
    make_application(company="B")
    make_application(company="C", applied_date=previous_month.isoformat())
    make_application(
        company="Old", applied_date=(today - timedelta(days=400)).isoformat()
    )

    months = client.get(f"{STATS}/monthly", headers=auth_headers).json()
    assert len(months) == 12
    assert months[-1] == {"month": f"{today.year}-{today.month:02d}", "count": 2}
    assert months[-2] == {
        "month": f"{previous_month.year}-{previous_month.month:02d}",
        "count": 1,
    }
    assert sum(m["count"] for m in months) == 3  # the 400-day-old one is excluded


def test_upcoming_returns_only_interviews_in_next_14_days(
    client, auth_headers, make_application
):
    make_application(company="Later", interview_date=future(5))
    make_application(company="Soon", interview_date=future(2))
    make_application(company="Too far", interview_date=future(30))
    make_application(company="No interview")
    response = client.get(f"{STATS}/upcoming", headers=auth_headers)
    assert [item["company"] for item in response.json()] == ["Soon", "Later"]


def test_upcoming_excludes_rejected_applications(
    client, auth_headers, make_application
):
    application = make_application(company="Rejected", interview_date=future(3))
    set_status(client, auth_headers, application["id"], "rejected")
    assert client.get(f"{STATS}/upcoming", headers=auth_headers).json() == []
