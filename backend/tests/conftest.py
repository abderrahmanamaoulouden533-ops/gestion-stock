import re
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.main import app
from app.config import settings
from app.database import get_db
from app.enums import RoleUtilisateur

try:
    from app.database import Base
except ImportError:
    from app.models.base import Base

# Hachage tolérant au nom de la fonction dans app.security
try:
    from app.security import hash_password as _hash
except ImportError:
    try:
        from app.security import get_password_hash as _hash
    except ImportError:
        from app.security import pwd_context
        _hash = pwd_context.hash

from app.models import Utilisateur, Categorie, Produit

# ------------------------------------------------------------------------------
# Base de test dediee (stock_db_test sur le meme serveur PostgreSQL)
# ------------------------------------------------------------------------------
TEST_DB_NAME = "stock_db_test"
_parts = settings.database_url.rsplit("/", 1)
TEST_DATABASE_URL = _parts[0] + "/" + TEST_DB_NAME
ADMIN_DATABASE_URL = _parts[0] + "/postgres"

# Creer la base si absente (connexion autocommit sur la base postgres)
_admin_engine = create_engine(ADMIN_DATABASE_URL, isolation_level="AUTOCOMMIT")
with _admin_engine.connect() as conn:
    exists = conn.execute(
        text("SELECT 1 FROM pg_database WHERE datname = :n"), {"n": TEST_DB_NAME}
    ).scalar()
    if not exists:
        conn.execute(text(f'CREATE DATABASE "{TEST_DB_NAME}"'))
_admin_engine.dispose()

test_engine = create_engine(TEST_DATABASE_URL, pool_pre_ping=True)
TestingSessionLocal = sessionmaker(bind=test_engine, autocommit=False, autoflush=False)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


# ------------------------------------------------------------------------------
# Fixtures
# ------------------------------------------------------------------------------
@pytest.fixture(scope="session", autouse=True)
def setup_schema():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(autouse=True)
def clean_db(setup_schema):
    tables = ", ".join(t.name for t in Base.metadata.sorted_tables)
    with test_engine.begin() as conn:
        conn.execute(text(f"TRUNCATE TABLE {tables} RESTART IDENTITY CASCADE"))
    yield


@pytest.fixture
def db():
    s = TestingSessionLocal()
    try:
        yield s
    finally:
        s.close()


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def _make_user(db, email, password, nom, role):
    kwargs = dict(email=email, nom=nom, role=role, actif=True, supprime=False)
    if hasattr(Utilisateur, "mot_de_passe_hash"):
        kwargs["mot_de_passe_hash"] = _hash(password)
    else:
        kwargs["mot_de_passe"] = _hash(password)
    u = Utilisateur(**kwargs)
    db.add(u)
    db.commit()
    db.refresh(u)
    return u


def _login(client, email, password):
    r = client.post("/auth/login", json={"email": email, "mot_de_passe": password})
    assert r.status_code == 200, r.text
    data = r.json()
    assert "access_token" in data
    return data["access_token"]


@pytest.fixture
def admin_token(db, client):
    _make_user(db, "admin@test.ma", "admin1234", "Admin Test", RoleUtilisateur.ADMIN)
    return _login(client, "admin@test.ma", "admin1234")


@pytest.fixture
def client_token(db, client):
    _make_user(db, "client@test.ma", "client1234", "Client Test", RoleUtilisateur.CLIENT)
    return _login(client, "client@test.ma", "client1234")


@pytest.fixture
def fournisseur_token(db, client):
    _make_user(db, "fourn@test.ma", "fourn1234", "Fourn Test", RoleUtilisateur.FOURNISSEUR)
    return _login(client, "fourn@test.ma", "fourn1234")


@pytest.fixture
def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}


@pytest.fixture
def client_headers(client_token):
    return {"Authorization": f"Bearer {client_token}"}


@pytest.fixture
def fournisseur_headers(fournisseur_token):
    return {"Authorization": f"Bearer {fournisseur_token}"}


@pytest.fixture
def sample_produit(db):
    cat = Categorie(nom="TestCat")
    db.add(cat)
    db.commit()
    db.refresh(cat)
    p = Produit(
        reference="TST-001",
        designation="Produit Test",
        categorie_id=cat.id,
        prix_vente=100,
        quantite_stock=10,
        seuil_min=2,
        supprime=False,
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    return {"id": p.id, "reference": p.reference, "stock": p.quantite_stock}