from sqlmodel import SQLModel, create_engine, Session
from contextlib import contextmanager

# Database URL SQLite
DATABASE_URL = "sqlite:///./erp_ai_data.db"

# Create engine
engine = create_engine(DATABASE_URL, echo=False)

# Init database: buat table jika belum ada
def init_db():
    from . import models
    SQLModel.metadata.create_all(engine)

# Session generator
@contextmanager
def get_session():
    with Session(engine) as session:
        yield session
