from sqlalchemy import func, select

from app.models.note import Note

BASE = "/api/v1/applications"


def test_add_and_list_notes(client, auth_headers, sample_application):
    url = f"{BASE}/{sample_application['id']}/notes"
    created = client.post(
        url, json={"body": "  Recruiter called  "}, headers=auth_headers
    )
    assert created.status_code == 201
    assert created.json()["body"] == "Recruiter called"  # trimmed
    notes = client.get(url, headers=auth_headers).json()
    assert len(notes) == 1


def test_notes_are_listed_newest_first(client, auth_headers, sample_application):
    url = f"{BASE}/{sample_application['id']}/notes"
    client.post(url, json={"body": "first"}, headers=auth_headers)
    client.post(url, json={"body": "second"}, headers=auth_headers)
    bodies = [n["body"] for n in client.get(url, headers=auth_headers).json()]
    assert bodies == ["second", "first"]


def test_invalid_note_bodies_return_422(client, auth_headers, sample_application):
    url = f"{BASE}/{sample_application['id']}/notes"
    for body in ("", "   ", "x" * 2001):
        response = client.post(url, json={"body": body}, headers=auth_headers)
        assert response.status_code == 422


def test_delete_note(client, auth_headers, sample_application):
    url = f"{BASE}/{sample_application['id']}/notes"
    note = client.post(url, json={"body": "temp"}, headers=auth_headers).json()
    assert client.delete(f"{url}/{note['id']}", headers=auth_headers).status_code == 204
    assert client.delete(f"{url}/{note['id']}", headers=auth_headers).status_code == 404
    assert client.get(url, headers=auth_headers).json() == []


def test_application_detail_includes_notes(client, auth_headers, sample_application):
    app_url = f"{BASE}/{sample_application['id']}"
    client.post(f"{app_url}/notes", json={"body": "hello"}, headers=auth_headers)
    detail = client.get(app_url, headers=auth_headers).json()
    assert [n["body"] for n in detail["notes"]] == ["hello"]


def test_deleting_application_cascades_to_notes(
    client, db, auth_headers, sample_application
):
    app_url = f"{BASE}/{sample_application['id']}"
    client.post(f"{app_url}/notes", json={"body": "bye"}, headers=auth_headers)
    client.delete(app_url, headers=auth_headers)
    assert db.scalar(select(func.count()).select_from(Note)) == 0
