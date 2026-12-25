import asyncio
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app
from backend.modules.auth.routes import get_auth_service
from backend.modules.auth.schemas import GoogleUserInfo
from backend.modules.auth.security import GoogleTokenVerifier, PasswordHasher, TokenManager
from backend.modules.auth.service import AuthService
from backend.modules.core.config import Settings
from backend.modules.core.database import BaseRepository, Database


def _delete_test_user(settings: Settings, email: str) -> None:
    async def _run() -> None:
        db = Database(settings)
        await db.open()
        try:
            await BaseRepository(db).run("DELETE FROM users WHERE email = %s", (email,))
        finally:
            await db.close()
            Database.reset_instance()

    asyncio.run(_run())


@pytest.mark.integration
def test_auth_full_cookie_flow(integration_settings: Settings) -> None:
    email = "auth.integration.test@example.com"
    _delete_test_user(integration_settings, email)

    app = create_app(integration_settings)
    try:
        with TestClient(app) as client:
            exams_resp = client.get("/auth/exams")
            assert exams_resp.status_code == 200
            exam_codes = [item["code"] for item in exams_resp.json()["data"]]
            assert exam_codes == ["GATE_CS", "GATE_DA"]

            bad_exam = client.post(
                "/auth/register",
                json={
                    "first_name": "Samar",
                    "last_name": "Choudhary",
                    "country": "India",
                    "preferred_exams": ["UNKNOWN_EXAM"],
                    "email": email,
                    "password": "Password1",
                    "confirm_password": "Password1",
                },
            )
            assert bad_exam.status_code == 422

            reg = client.post(
                "/auth/register",
                json={
                    "first_name": "Samar",
                    "middle_name": "Singh",
                    "last_name": "Choudhary",
                    "country": "India",
                    "preferred_exams": ["gate da", "gate_cs"],
                    "email": email,
                    "password": "Password1",
                    "confirm_password": "Password1",
                },
            )
            assert reg.status_code == 201
            assert reg.json()["data"]["full_name"] == "Samar Singh Choudhary"
            assert reg.json()["data"]["role"] == "USER"
            assert reg.json()["data"]["country"] == "IN"
            assert reg.json()["data"]["preferred_exams"] == ["GATE_DA", "GATE_CS"]
            assert "access_token" in client.cookies
            assert "refresh_token" in client.cookies

            dup = client.post(
                "/auth/register",
                json={
                    "first_name": "Samar",
                    "last_name": "Choudhary",
                    "country": "India",
                    "preferred_exams": ["GATE_DA"],
                    "email": email,
                    "password": "Password1",
                    "confirm_password": "Password1",
                },
            )
            assert dup.status_code == 409

            me = client.get("/auth/me")
            assert me.status_code == 200
            assert me.json()["data"]["email"] == email
            assert me.json()["data"]["role"] == "USER"

            old_refresh = client.cookies.get("refresh_token")
            ref = client.post("/auth/refresh")
            assert ref.status_code == 200
            new_refresh = client.cookies.get("refresh_token")
            assert new_refresh and new_refresh != old_refresh

            client.cookies.clear()
            client.cookies.set("refresh_token", old_refresh or "", path="/auth")
            reused = client.post("/auth/refresh")
            assert reused.status_code == 401

            bad_login = client.post(
                "/auth/login",
                json={"email": email, "password": "WrongPassword1"},
            )
            assert bad_login.status_code == 401

            good_login = client.post(
                "/auth/login",
                json={"email": email, "password": "Password1"},
            )
            assert good_login.status_code == 200

            logout = client.post("/auth/logout")
            assert logout.status_code == 200
            assert client.get("/auth/me").status_code == 401
    finally:
        Database.reset_instance()
        _delete_test_user(integration_settings, email)


@pytest.mark.integration
def test_google_login_unregistered_returns_401_with_prefill(
    integration_settings: Settings,
) -> None:
    app = create_app(integration_settings)
    fake_verifier = MagicMock(spec=GoogleTokenVerifier)
    fake_verifier.verify.return_value = GoogleUserInfo(
        email="new.google.user@example.com",
        first_name="Riya",
        middle_name=None,
        last_name="Sharma",
    )

    with TestClient(app) as client:
        db = Database(integration_settings)
        from backend.modules.auth.repository import AuthRepository

        app.dependency_overrides[get_auth_service] = lambda: AuthService(
            db=db,
            repo=AuthRepository(db),
            hasher=PasswordHasher(),
            tokens=TokenManager(integration_settings),
            google_verifier=fake_verifier,
        )
        resp = client.post("/auth/google", json={"id_token": "fake-google-token"})
        assert resp.status_code == 401
        body = resp.json()
        assert body["error"]["code"] == "user_not_registered"
        assert body["error"]["details"] == {
            "email": "new.google.user@example.com",
            "first_name": "Riya",
            "middle_name": None,
            "last_name": "Sharma",
        }
