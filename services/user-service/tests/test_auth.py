class TestRegister:

    def test_register_success(self, client):
        resp = client.post(
            "/register",
            json={"email": "new@example.com", "password": "secret123"},
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["email"] == "new@example.com"
        assert "id" in data
        assert "created_at" in data
        # Password hash must NOT be in response
        assert "password_hash" not in data
        assert "password" not in data

    def test_register_duplicate_email(self, client, registered_user):
        resp = client.post(
            "/register",
            json={"email": "test@example.com", "password": "other123"},
        )
        assert resp.status_code == 409
        assert resp.json()["detail"] == "Email already registered"

    def test_register_invalid_email(self, client):
        resp = client.post(
            "/register",
            json={"email": "not-an-email", "password": "secret123"},
        )
        assert resp.status_code == 422

    def test_register_missing_password(self, client):
        resp = client.post("/register", json={"email": "test@example.com"})
        assert resp.status_code == 422

    def test_register_missing_email(self, client):
        resp = client.post("/register", json={"password": "secret123"})
        assert resp.status_code == 422


class TestLogin:

    def test_login_success(self, client, registered_user):
        resp = client.post(
            "/login",
            json={"email": "test@example.com", "password": "secret123"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_wrong_password(self, client, registered_user):
        resp = client.post(
            "/login",
            json={"email": "test@example.com", "password": "wrong"},
        )
        assert resp.status_code == 401
        assert resp.json()["detail"] == "Invalid credentials"

    def test_login_nonexistent_user(self, client):
        resp = client.post(
            "/login",
            json={"email": "nobody@example.com", "password": "secret123"},
        )
        assert resp.status_code == 401

    def test_login_invalid_email_format(self, client):
        resp = client.post(
            "/login",
            json={"email": "bad-email", "password": "secret123"},
        )
        assert resp.status_code == 422


class TestProfile:

    def test_profile_success(self, client, auth_header):
        resp = client.get("/profile", headers=auth_header)
        assert resp.status_code == 200
        data = resp.json()
        assert data["email"] == "test@example.com"
        assert "id" in data
        assert "created_at" in data
        assert "password_hash" not in data

    def test_profile_no_token(self, client):
        resp = client.get("/profile")
        assert resp.status_code == 403

    def test_profile_invalid_token(self, client):
        resp = client.get("/profile", headers={"Authorization": "Bearer garbage"})
        assert resp.status_code == 401

    def test_profile_expired_token(self, client, registered_user):
        import jwt
        from datetime import datetime, timedelta, timezone
        from app.core.config import JWT_SECRET, JWT_ALGORITHM

        payload = {
            "sub": str(registered_user["id"]),
            "exp": datetime.now(timezone.utc) - timedelta(hours=1),
        }
        token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
        resp = client.get("/profile", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 401
