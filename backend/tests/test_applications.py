from datetime import UTC, date, datetime, timedelta

import pytest

BASE = "/api/v1/applications"


def future(days: int) -> str:
    return (datetime.now(UTC) + timedelta(days=days)).isoformat()


# ---------- create ----------


def test_create_application(client, auth_headers):
    response = client.post(
        BASE,
        json={
            "company": "  Acme  ",
            "role_title": "Backend Developer",
            "salary_min": 40000,
            "salary_max": 60000,
        },
        headers=auth_headers,
    )
    assert response.status_code == 201
    body = response.json()
    assert body["company"] == "Acme"  # trimmed
    assert body["status"] == "applied"
    assert body["applied_date"] == date.today().isoformat()
    assert "user_id" not in body


def test_create_requires_auth(client):
    response = client.post(BASE, json={"company": "Acme", "role_title": "Dev"})
    assert response.status_code == 401


def test_create_with_future_interview_date(client, auth_headers):
    response = client.post(
        BASE,
        json={"company": "Acme", "role_title": "Dev", "interview_date": future(3)},
        headers=auth_headers,
    )
    assert response.status_code == 201


@pytest.mark.parametrize(
    "payload",
    [
        {"role_title": "Dev"},  # company missing
        {"company": "   ", "role_title": "Dev"},  # company blank
        {"company": "Acme", "role_title": "Dev", "salary_min": 90, "salary_max": 10},
        {
            "company": "Acme",
            "role_title": "Dev",
            "interview_date": "2020-01-01T10:00:00+00:00",
        },
        {"company": "Acme", "role_title": "Dev", "status": "hired"},
        {"company": "Acme", "role_title": "Dev", "job_url": "acme.com/jobs"},
    ],
)
def test_create_invalid_payload_returns_422(client, auth_headers, payload):
    response = client.post(BASE, json=payload, headers=auth_headers)
    assert response.status_code == 422


# ---------- get / update / delete ----------


def test_get_application_includes_initial_history(
    client, auth_headers, sample_application
):
    response = client.get(f"{BASE}/{sample_application['id']}", headers=auth_headers)
    assert response.status_code == 200
    history = response.json()["history"]
    assert len(history) == 1
    assert history[0]["from_status"] is None
    assert history[0]["to_status"] == "applied"


def test_get_missing_application_returns_404(client, auth_headers):
    assert client.get(f"{BASE}/999999", headers=auth_headers).status_code == 404


def test_update_changes_only_given_fields(client, auth_headers, sample_application):
    response = client.patch(
        f"{BASE}/{sample_application['id']}",
        json={"location": "Dhaka"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["location"] == "Dhaka"
    assert body["company"] == "Acme"
    assert body["salary_min"] == 40000


def test_update_rejects_status_field(client, auth_headers, sample_application):
    response = client.patch(
        f"{BASE}/{sample_application['id']}",
        json={"status": "offer"},
        headers=auth_headers,
    )
    assert response.status_code == 422


def test_update_salary_conflict_is_rejected_and_rolled_back(
    client, auth_headers, sample_application
):
    url = f"{BASE}/{sample_application['id']}"
    response = client.patch(url, json={"salary_min": 99999}, headers=auth_headers)
    assert response.status_code == 422
    assert client.get(url, headers=auth_headers).json()["salary_min"] == 40000


def test_delete_application(client, auth_headers, sample_application):
    url = f"{BASE}/{sample_application['id']}"
    assert client.delete(url, headers=auth_headers).status_code == 204
    assert client.get(url, headers=auth_headers).status_code == 404


# ---------- list: pagination, filters, search, sort ----------


def test_list_pagination(client, auth_headers, make_application):
    for index in range(5):
        make_application(company=f"Company {index}")
    response = client.get(
        BASE, params={"page": 2, "page_size": 2}, headers=auth_headers
    )
    body = response.json()
    assert response.status_code == 200
    assert body["total"] == 5
    assert body["page"] == 2
    assert len(body["items"]) == 2


def test_list_rejects_oversized_page_size(client, auth_headers):
    response = client.get(BASE, params={"page_size": 101}, headers=auth_headers)
    assert response.status_code == 422


def test_list_rejects_unknown_query_parameter(client, auth_headers):
    response = client.get(BASE, params={"statuss": "offer"}, headers=auth_headers)
    assert response.status_code == 422


def test_list_filters_by_status(client, auth_headers, make_application):
    make_application(company="A")
    second = make_application(company="B")
    client.patch(
        f"{BASE}/{second['id']}/status", json={"status": "offer"}, headers=auth_headers
    )
    response = client.get(BASE, params={"status": "offer"}, headers=auth_headers)
    assert [item["company"] for item in response.json()["items"]] == ["B"]


def test_list_filters_by_source_case_insensitive(
    client, auth_headers, make_application
):
    make_application(company="A", source="LinkedIn")
    make_application(company="B", source="Bdjobs")
    response = client.get(BASE, params={"source": "linkedin"}, headers=auth_headers)
    assert [item["company"] for item in response.json()["items"]] == ["A"]


def test_list_filters_by_date_range(client, auth_headers, make_application):
    make_application(company="Jan", applied_date="2026-01-10")
    make_application(company="Feb", applied_date="2026-02-10")
    make_application(company="Mar", applied_date="2026-03-10")
    response = client.get(
        BASE,
        params={"from_date": "2026-02-01", "to_date": "2026-02-28"},
        headers=auth_headers,
    )
    assert [item["company"] for item in response.json()["items"]] == ["Feb"]


def test_list_rejects_reversed_date_range(client, auth_headers):
    response = client.get(
        BASE,
        params={"from_date": "2026-03-01", "to_date": "2026-02-01"},
        headers=auth_headers,
    )
    assert response.status_code == 422


def test_list_search_matches_company_or_role(client, auth_headers, make_application):
    make_application(company="Acme Corp", role_title="Backend Developer")
    make_application(company="Globex", role_title="Data Engineer")

    def companies(query: str) -> list[str]:
        response = client.get(BASE, params={"q": query}, headers=auth_headers)
        return [item["company"] for item in response.json()["items"]]

    assert companies("acme") == ["Acme Corp"]
    assert companies("ENGINEER") == ["Globex"]
    assert companies("nothing-matches") == []


def test_list_search_treats_wildcards_literally(client, auth_headers, make_application):
    make_application(company="Acme")
    response = client.get(BASE, params={"q": "%"}, headers=auth_headers)
    assert response.json()["total"] == 0


def test_list_default_sort_is_newest_first(client, auth_headers, make_application):
    make_application(company="Jan", applied_date="2026-01-01")
    make_application(company="Mar", applied_date="2026-03-01")
    make_application(company="Feb", applied_date="2026-02-01")
    response = client.get(BASE, headers=auth_headers)
    assert [item["company"] for item in response.json()["items"]] == [
        "Mar",
        "Feb",
        "Jan",
    ]


def test_list_sort_by_company_ignores_case(client, auth_headers, make_application):
    for name in ("bravo", "Alpha", "charlie"):
        make_application(company=name)
    response = client.get(BASE, params={"sort": "company"}, headers=auth_headers)
    assert [item["company"] for item in response.json()["items"]] == [
        "Alpha",
        "bravo",
        "charlie",
    ]


def test_list_rejects_invalid_sort(client, auth_headers):
    response = client.get(BASE, params={"sort": "salary"}, headers=auth_headers)
    assert response.status_code == 422
