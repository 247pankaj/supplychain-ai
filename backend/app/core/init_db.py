from backend.app.core.database import Base, engine
from backend.app.models import Document


def create_tables() -> None:
    Base.metadata.create_all(bind=engine)
