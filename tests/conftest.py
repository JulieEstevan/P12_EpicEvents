import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, User
from database.database import get_db

# === Fixture DB en mémoire ===
@pytest.fixture(scope="function")
def test_db():
    engine = create_engine("sqlite:///:memory:", echo=False)
    TestingSessionLocal = sessionmaker(bind=engine)
    Base.metadata.create_all(engine)
    db = TestingSessionLocal()
    yield db
    db.close()

# Patch le get_db pour renvoyer test_db
@pytest.fixture(autouse=True)
def override_get_db(monkeypatch, test_db):
    def _get_db():
        yield test_db
    monkeypatch.setattr("database.database.get_db", _get_db)

@pytest.fixture(autouse=True)
def auth_state(monkeypatch):
    """
    Remet l'état d'authentification à zéro avant chaque test.
    """
    # Toujours commencer comme si aucun utilisateur n'était loggué
    monkeypatch.setattr("commands.general.is_logged_in", lambda: False)
    monkeypatch.setattr("commands.general.clear_token", lambda: None)

    yield  # les tests s'exécutent ici

    # Après le test, on nettoie encore pour éviter les fuites
    monkeypatch.setattr("commands.general.is_logged_in", lambda: False)
    monkeypatch.setattr("commands.general.clear_token", lambda: None)
