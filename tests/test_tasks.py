from datetime import date, timedelta


def test_root_serves_frontend_index(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Task Board" in response.text


def test_create_task_valid_returns_201_with_full_body(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Write tests",
            "description": "Module 2",
            "status": "ToDo",
            "priority": "High",
            "assignee": "Alex",
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Write tests"
    assert body["description"] == "Module 2"
    assert body["status"] == "ToDo"
    assert body["priority"] == "High"
    assert body["assignee"] == "Alex"
    assert "id" in body
    assert "created_at" in body
    assert "updated_at" in body


def test_create_task_missing_title_returns_422(client):
    response = client.post("/tasks", json={})
    assert response.status_code == 422


def test_create_task_blank_title_returns_422(client):
    response = client.post("/tasks", json={"title": "   "})
    assert response.status_code == 422


def test_create_task_invalid_priority_returns_422(client):
    response = client.post("/tasks", json={"title": "Valid", "priority": "Urgent"})
    assert response.status_code == 422


def test_create_task_unknown_field_returns_422(client):
    response = client.post("/tasks", json={"title": "Valid", "unexpected": "nope"})
    assert response.status_code == 422


def test_list_tasks_empty_returns_200_and_empty_list(client):
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.json() == []


def test_list_tasks_filter_by_status_no_match_returns_200_and_empty_list(client, created_task):
    response = client.get("/tasks", params={"status": "Done"})
    assert response.status_code == 200
    assert response.json() == []


def test_list_tasks_filter_by_priority_returns_only_matches(client):
    client.post("/tasks", json={"title": "Low task", "priority": "Low"})
    client.post("/tasks", json={"title": "High task", "priority": "High"})
    response = client.get("/tasks", params={"priority": "High"})
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["priority"] == "High"


def test_get_task_by_id_returns_task(client, created_task):
    response = client.get(f"/tasks/{created_task['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created_task["id"]


def test_get_task_by_id_not_found_returns_404_with_detail(client):
    response = client.get("/tasks/does-not-exist")
    assert response.status_code == 404
    assert response.json()["detail"] == "Task with id does-not-exist not found"


def test_patch_partial_update_keeps_other_fields(client, created_task):
    response = client.patch(
        f"/tasks/{created_task['id']}",
        json={"description": "Updated description"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["title"] == created_task["title"]
    assert body["description"] == "Updated description"
    assert body["status"] == created_task["status"]


def test_patch_not_found_returns_404(client):
    response = client.patch("/tasks/does-not-exist", json={"title": "New title"})
    assert response.status_code == 404


def test_patch_valid_transition_todo_to_inprogress_returns_200(client, created_task):
    response = client.patch(
        f"/tasks/{created_task['id']}",
        json={"status": "InProgress"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "InProgress"


def test_patch_invalid_transition_todo_to_done_returns_422(client, created_task):
    response = client.patch(
        f"/tasks/{created_task['id']}",
        json={"status": "Done"},
    )
    assert response.status_code == 422


def test_patch_same_status_returns_422(client, created_task):
    response = client.patch(
        f"/tasks/{created_task['id']}",
        json={"status": "ToDo"},
    )
    assert response.status_code == 422


def test_delete_existing_returns_204_no_body(client, created_task):
    response = client.delete(f"/tasks/{created_task['id']}")
    assert response.status_code == 204
    assert response.content == b""


def test_delete_missing_returns_404(client):
    response = client.delete("/tasks/does-not-exist")
    assert response.status_code == 404


def test_patch_reopen_done_to_inprogress_returns_422(client):
    # create a task that is already Done
    create_resp = client.post("/tasks", json={"title": "Complete release", "status": "Done", "priority": "Low"})
    assert create_resp.status_code == 201
    task = create_resp.json()
    task_id = task["id"]

    # attempt to reopen (Done -> InProgress) which should be rejected per policy
    patch_resp = client.patch(f"/tasks/{task_id}", json={"status": "InProgress"})
    assert patch_resp.status_code == 422
    body = patch_resp.json()
    assert "detail" in body
    assert "Invalid status transition" in body["detail"]


def test_create_task_with_valid_due_date_returns_201_and_due_date(client):
    due_date = (date.today() + timedelta(days=2)).isoformat()

    response = client.post(
        "/tasks",
        json={
            "title": "Task with due date",
            "due_date": due_date,
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["due_date"] == due_date


def test_create_task_with_invalid_due_date_returns_422_and_creates_nothing(client):
    before = client.get("/tasks")
    assert before.status_code == 200
    before_count = len(before.json())

    response = client.post(
        "/tasks",
        json={
            "title": "Bad due date",
            "due_date": "07/29/2026",
        },
    )

    assert response.status_code == 422

    after = client.get("/tasks")
    assert after.status_code == 200
    assert len(after.json()) == before_count


def test_patch_update_due_date_valid_returns_200_and_updates_field(client, created_task):
    due_date = (date.today() + timedelta(days=5)).isoformat()

    response = client.patch(
        f"/tasks/{created_task['id']}",
        json={"due_date": due_date},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["due_date"] == due_date


def test_patch_invalid_due_date_returns_422_and_task_is_unchanged(client, created_task):
    before = client.get(f"/tasks/{created_task['id']}")
    assert before.status_code == 200
    before_body = before.json()

    response = client.patch(
        f"/tasks/{created_task['id']}",
        json={"due_date": "not-a-date"},
    )

    assert response.status_code == 422

    after = client.get(f"/tasks/{created_task['id']}")
    assert after.status_code == 200
    assert after.json() == before_body


def test_task_with_past_due_date_and_non_done_status_is_overdue(client):
    past_due = (date.today() - timedelta(days=1)).isoformat()
    create_response = client.post(
        "/tasks",
        json={
            "title": "Overdue task",
            "status": "ToDo",
            "due_date": past_due,
        },
    )
    assert create_response.status_code == 201
    task_id = create_response.json()["id"]

    response = client.get(f"/tasks/{task_id}")
    assert response.status_code == 200
    body = response.json()
    assert body["due_date"] == past_due
    assert body["is_overdue"] is True


def test_task_with_past_due_date_and_done_status_is_not_overdue(client):
    past_due = (date.today() - timedelta(days=1)).isoformat()
    create_response = client.post(
        "/tasks",
        json={
            "title": "Done task",
            "status": "Done",
            "due_date": past_due,
        },
    )
    assert create_response.status_code == 201
    task_id = create_response.json()["id"]

    response = client.get(f"/tasks/{task_id}")
    assert response.status_code == 200
    assert response.json()["is_overdue"] is False


def test_task_with_no_due_date_is_not_overdue(client):
    create_response = client.post(
        "/tasks",
        json={
            "title": "No due date task",
            "status": "ToDo",
        },
    )
    assert create_response.status_code == 201
    task_id = create_response.json()["id"]

    response = client.get(f"/tasks/{task_id}")
    assert response.status_code == 200
    body = response.json()
    assert body["due_date"] is None
    assert body["is_overdue"] is False


def test_list_tasks_overdue_true_filters_and_combines_with_status_and_priority(client):
    past_due = (date.today() - timedelta(days=1)).isoformat()
    future_due = (date.today() + timedelta(days=2)).isoformat()

    overdue_todo_high = client.post(
        "/tasks",
        json={
            "title": "Overdue ToDo High",
            "status": "ToDo",
            "priority": "High",
            "due_date": past_due,
        },
    )
    assert overdue_todo_high.status_code == 201

    not_overdue_future = client.post(
        "/tasks",
        json={
            "title": "Future ToDo High",
            "status": "ToDo",
            "priority": "High",
            "due_date": future_due,
        },
    )
    assert not_overdue_future.status_code == 201

    not_overdue_done = client.post(
        "/tasks",
        json={
            "title": "Past Done High",
            "status": "Done",
            "priority": "High",
            "due_date": past_due,
        },
    )
    assert not_overdue_done.status_code == 201

    overdue_inprogress_low = client.post(
        "/tasks",
        json={
            "title": "Overdue InProgress Low",
            "status": "InProgress",
            "priority": "Low",
            "due_date": past_due,
        },
    )
    assert overdue_inprogress_low.status_code == 201

    overdue_only = client.get("/tasks", params={"overdue": "true"})
    assert overdue_only.status_code == 200
    overdue_titles = sorted(task["title"] for task in overdue_only.json())
    assert overdue_titles == ["Overdue InProgress Low", "Overdue ToDo High"]

    overdue_status = client.get("/tasks", params={"overdue": "true", "status": "ToDo"})
    assert overdue_status.status_code == 200
    status_titles = [task["title"] for task in overdue_status.json()]
    assert status_titles == ["Overdue ToDo High"]

    overdue_priority = client.get("/tasks", params={"overdue": "true", "priority": "Low"})
    assert overdue_priority.status_code == 200
    priority_titles = [task["title"] for task in overdue_priority.json()]
    assert priority_titles == ["Overdue InProgress Low"]


def test_list_tasks_overdue_true_with_no_overdue_returns_200_empty_list(client):
    future_due = (date.today() + timedelta(days=3)).isoformat()

    create_response = client.post(
        "/tasks",
        json={
            "title": "Not overdue",
            "status": "ToDo",
            "due_date": future_due,
        },
    )
    assert create_response.status_code == 201

    response = client.get("/tasks", params={"overdue": "true"})
    assert response.status_code == 200
    assert response.json() == []
