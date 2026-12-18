BASE = "/api/v1/applications"


def test_change_status_adds_history_row(client, auth_headers, sample_application):
    response = client.patch(
        f"{BASE}/{sample_application['id']}/status",
        json={"status": "interview"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "interview"
    assert [(h["from_status"], h["to_status"]) for h in body["history"]] == [
        (None, "applied"),
        ("applied", "interview"),
    ]


def test_same_status_adds_no_history_row(client, auth_headers, sample_application):
    response = client.patch(
        f"{BASE}/{sample_application['id']}/status",
        json={"status": "applied"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert len(response.json()["history"]) == 1


def test_invalid_status_returns_422(client, auth_headers, sample_application):
    response = client.patch(
        f"{BASE}/{sample_application['id']}/status",
        json={"status": "hired"},
        headers=auth_headers,
    )
    assert response.status_code == 422
