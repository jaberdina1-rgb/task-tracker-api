def test_add_comment_valid_returns_201_with_body(client, created_task):
    response = client.post(
        f"/tasks/{created_task['id']}/comments",
        json={"text": "Looks good to me"},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["text"] == "Looks good to me"
    assert "id" in body
    assert "created_at" in body


def test_add_comment_strips_whitespace(client, created_task):
    response = client.post(
        f"/tasks/{created_task['id']}/comments",
        json={"text": "  padded  "},
    )
    assert response.status_code == 201
    assert response.json()["text"] == "padded"


def test_add_comment_blank_text_returns_422(client, created_task):
    response = client.post(
        f"/tasks/{created_task['id']}/comments",
        json={"text": "   "},
    )
    assert response.status_code == 422


def test_add_comment_missing_text_returns_422(client, created_task):
    response = client.post(f"/tasks/{created_task['id']}/comments", json={})
    assert response.status_code == 422


def test_add_comment_unknown_field_returns_422(client, created_task):
    response = client.post(
        f"/tasks/{created_task['id']}/comments",
        json={"text": "valid", "unexpected": "nope"},
    )
    assert response.status_code == 422


def test_add_comment_task_not_found_returns_404(client):
    response = client.post("/tasks/does-not-exist/comments", json={"text": "hi"})
    assert response.status_code == 404
    assert response.json()["detail"] == "Task with id does-not-exist not found"


def test_list_comments_empty_returns_200_and_empty_list(client, created_task):
    response = client.get(f"/tasks/{created_task['id']}/comments")
    assert response.status_code == 200
    assert response.json() == []


def test_list_comments_returns_in_order_added(client, created_task):
    client.post(f"/tasks/{created_task['id']}/comments", json={"text": "first"})
    client.post(f"/tasks/{created_task['id']}/comments", json={"text": "second"})

    response = client.get(f"/tasks/{created_task['id']}/comments")
    assert response.status_code == 200
    texts = [comment["text"] for comment in response.json()]
    assert texts == ["first", "second"]


def test_list_comments_task_not_found_returns_404(client):
    response = client.get("/tasks/does-not-exist/comments")
    assert response.status_code == 404


def test_get_task_includes_comments(client, created_task):
    client.post(f"/tasks/{created_task['id']}/comments", json={"text": "hello"})

    response = client.get(f"/tasks/{created_task['id']}")
    assert response.status_code == 200
    comments = response.json()["comments"]
    assert len(comments) == 1
    assert comments[0]["text"] == "hello"


def test_delete_comment_existing_returns_204_no_body(client, created_task):
    add_resp = client.post(f"/tasks/{created_task['id']}/comments", json={"text": "to delete"})
    comment_id = add_resp.json()["id"]

    response = client.delete(f"/tasks/{created_task['id']}/comments/{comment_id}")
    assert response.status_code == 204
    assert response.content == b""

    list_resp = client.get(f"/tasks/{created_task['id']}/comments")
    assert list_resp.json() == []


def test_delete_comment_missing_comment_returns_404(client, created_task):
    response = client.delete(f"/tasks/{created_task['id']}/comments/does-not-exist")
    assert response.status_code == 404
    assert "Comment with id does-not-exist not found" in response.json()["detail"]


def test_delete_comment_missing_task_returns_404(client):
    response = client.delete("/tasks/does-not-exist/comments/also-missing")
    assert response.status_code == 404
    assert response.json()["detail"] == "Task with id does-not-exist not found"
