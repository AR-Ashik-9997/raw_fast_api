from fastapi.testclient import TestClient
from fastapi import status
from models import Todos


def todo_payload(todo_id=1, title="Test todo"):
    return {
        "id": todo_id,
        "title": title,
        "description": "Test description",
        "priority": 3,
        "completed": False,
    }


def test_create_todo(client: TestClient, db_session):
    response = client.post("/create/", json=todo_payload())

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["message"] == "To do created successfully"

    todo = db_session.query(Todos).first()
    assert todo is not None
    assert todo.title == "Test todo"
    assert todo.owner_id == 1


def test_read_todos_filters_by_owner(client: TestClient, db_session):
    db_session.add(Todos(**todo_payload(), owner_id=1))
    db_session.add(Todos(**todo_payload(todo_id=2, title="Other"), owner_id=2))
    db_session.commit()

    response = client.get("/")

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Test todo"


def test_read_specific_todo(client: TestClient, db_session):
    db_session.add(Todos(**todo_payload(), owner_id=1))
    db_session.commit()

    response = client.get("/todo/1")

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["title"] == "Test todo"


def test_read_missing_todo_returns_404(client: TestClient):
    response = client.get("/todo/999")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"] == "To do not found"


def test_update_todo(client: TestClient, db_session):
    db_session.add(Todos(**todo_payload(), owner_id=1))
    db_session.commit()

    response = client.put(
        "/edit/1",
        json={"title": "Updated", "completed": True},
    )

    assert response.status_code == status.HTTP_200_OK
    todo = db_session.query(Todos).filter(Todos.id == 1).first()
    assert todo.title == "Updated"
    assert todo.completed is True


def test_delete_todo(client: TestClient, db_session):
    db_session.add(Todos(**todo_payload(), owner_id=1))
    db_session.commit()

    response = client.delete("/delete/1")

    assert response.status_code == status.HTTP_200_OK
    assert db_session.query(Todos).count() == 0


def test_admin_requires_admin_role(client: TestClient):
    response = client.get("/admin/todo")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_admin_can_read_and_delete_todos(client: TestClient, db_session):
    import main
    from router import admin

    db_session.add(Todos(**todo_payload(), owner_id=1))
    db_session.commit()

    def admin_user():
        return {"username": "admin", "id": 1, "role": "admin"}

    main.app.dependency_overrides[main.get_current_user] = admin_user
    main.app.dependency_overrides[admin.get_current_user] = admin_user

    read_response = client.get("/admin/todo")
    delete_response = client.delete("/admin/delete/1")

    assert read_response.status_code == status.HTTP_200_OK
    assert len(read_response.json()) == 1
    assert delete_response.status_code == status.HTTP_200_OK
