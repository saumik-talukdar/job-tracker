import pytest

BASE = "/api/v1/applications"


@pytest.mark.parametrize(
    ("method", "suffix", "body"),
    [
        ("GET", "", None),
        ("PATCH", "", {"location": "Dhaka"}),
        ("PATCH", "/status", {"status": "offer"}),
        ("DELETE", "", None),
        ("GET", "/notes", None),
        ("POST", "/notes", {"body": "hello"}),
    ],
)
def test_foreign_application_returns_404(
    client, other_user_headers, sample_application, method, suffix, body
):
    url = f"{BASE}/{sample_application['id']}{suffix}"
    response = client.request(method, url, json=body, headers=other_user_headers)
    assert response.status_code == 404


def test_list_never_contains_other_users_rows(
    client, auth_headers, other_user_headers, make_application
):
    make_application(company="Mine")
    make_application(headers=other_user_headers, company="Theirs")
    response = client.get(BASE, headers=auth_headers)
    assert [item["company"] for item in response.json()["items"]] == ["Mine"]


def test_failed_foreign_attempts_leave_data_unchanged(
    client, auth_headers, other_user_headers, sample_application
):
    url = f"{BASE}/{sample_application['id']}"
    client.patch(url, json={"company": "Hacked"}, headers=other_user_headers)
    client.delete(url, headers=other_user_headers)
    response = client.get(url, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["company"] == "Acme"


def test_foreign_note_cannot_be_deleted(
    client, auth_headers, other_user_headers, sample_application
):
    app_url = f"{BASE}/{sample_application['id']}"
    note = client.post(
        f"{app_url}/notes", json={"body": "private"}, headers=auth_headers
    ).json()
    response = client.delete(
        f"{app_url}/notes/{note['id']}", headers=other_user_headers
    )
    assert response.status_code == 404
    assert len(client.get(f"{app_url}/notes", headers=auth_headers).json()) == 1
