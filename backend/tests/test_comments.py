from app import db, Task, Comment


def test_create_comment(client, app_context):
    task = Task.query.first()
    resp = client.post(
        f"/api/tasks/{task.id}/comments", json={"content": "First comment"}
    )
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["content"] == "First comment"
    assert data["task_id"] == task.id


def test_list_comments(client, app_context):
    task = Task.query.first()
    db.session.add(Comment(task_id=task.id, content="Existing"))
    db.session.commit()

    resp = client.get(f"/api/tasks/{task.id}/comments")
    assert resp.status_code == 200
    data = resp.get_json()
    assert len(data) == 1
    assert data[0]["content"] == "Existing"


def test_update_comment(client, app_context):
    task = Task.query.first()
    comment = Comment(task_id=task.id, content="Old")
    db.session.add(comment)
    db.session.commit()

    resp = client.put(f"/api/comments/{comment.id}", json={"content": "New"})
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["content"] == "New"


def test_update_comment_requires_content(client, app_context):
    task = Task.query.first()
    comment = Comment(task_id=task.id, content="Old")
    db.session.add(comment)
    db.session.commit()

    resp = client.put(f"/api/comments/{comment.id}", json={})
    assert resp.status_code == 400


def test_delete_comment(client, app_context):
    task = Task.query.first()
    comment = Comment(task_id=task.id, content="Delete me")
    db.session.add(comment)
    db.session.commit()

    resp = client.delete(f"/api/comments/{comment.id}")
    assert resp.status_code == 204
    assert Comment.query.get(comment.id) is None

