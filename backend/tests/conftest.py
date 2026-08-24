import pytest
from app.database import engine, Base, SessionLocal, migrate_schema
from app import models
from app.seeds.sample_meetings import seed_database

@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    Base.metadata.create_all(bind=engine)
    migrate_schema()
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield
