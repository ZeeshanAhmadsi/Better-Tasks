import pytest

from app import create_app, db, Task


@pytest.fixture()
def app():
    test_app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        }
    )
    with test_app.app_context():
        db.create_all()
        seed_task = Task(title="Test task", description="For comments")
        db.session.add(seed_task)
        db.session.commit()
    yield test_app


@pytest.fixture()
def app_context(app):
    with app.app_context():
        yield


@pytest.fixture()
def client(app):
    return app.test_client()

