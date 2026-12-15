import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import database
import models


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    models.Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(
        autoflush=False,
        autocommit=False,
        bind=engine,
    )

    database.engine = engine
    database.SessionLocal = TestingSessionLocal

    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        models.Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_session):
    import main
    from router import auth, admin

    def override_main_db():
        yield db_session

    def override_auth_db():
        yield db_session

    def override_admin_db():
        yield db_session

    def override_user():
        return {"username": "testuser", "id": 1, "role": "user"}

    main.app.dependency_overrides[main.get_db] = override_main_db
    main.app.dependency_overrides[auth.get_db] = override_auth_db
    main.app.dependency_overrides[admin.get_db] = override_admin_db
    main.app.dependency_overrides[main.get_current_user] = override_user
    main.app.dependency_overrides[auth.get_current_user] = override_user

    with TestClient(main.app) as test_client:
        yield test_client

    main.app.dependency_overrides.clear()
