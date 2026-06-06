class TestCreateCategory:

    def test_create_category_success(self, client, auth_header):
        resp = client.post(
            "/categories",
            json={"name": "Electronics", "description": "Electronic devices"},
            headers=auth_header,
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == "Electronics"
        assert data["description"] == "Electronic devices"
        assert "id" in data
        assert "created_at" in data

    def test_create_category_without_description(self, client, auth_header):
        resp = client.post(
            "/categories",
            json={"name": "Books"},
            headers=auth_header,
        )
        assert resp.status_code == 201
        assert resp.json()["description"] is None

    def test_create_category_duplicate_name(self, client, auth_header):
        client.post(
            "/categories",
            json={"name": "Electronics"},
            headers=auth_header,
        )
        resp = client.post(
            "/categories",
            json={"name": "Electronics"},
            headers=auth_header,
        )
        assert resp.status_code == 409
        assert resp.json()["detail"] == "Category already exists"

    def test_create_category_no_auth(self, client):
        resp = client.post("/categories", json={"name": "Books"})
        assert resp.status_code == 403

    def test_create_category_expired_token(self, client, expired_header):
        resp = client.post(
            "/categories",
            json={"name": "Books"},
            headers=expired_header,
        )
        assert resp.status_code == 401

    def test_create_category_invalid_token(self, client):
        resp = client.post(
            "/categories",
            json={"name": "Books"},
            headers={"Authorization": "Bearer invalid-token"},
        )
        assert resp.status_code == 401

    def test_create_category_missing_name(self, client, auth_header):
        resp = client.post(
            "/categories",
            json={"description": "No name provided"},
            headers=auth_header,
        )
        assert resp.status_code == 422


class TestListCategories:

    def test_list_categories_empty(self, client):
        resp = client.get("/categories")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_list_categories_with_data(self, client, auth_header):
        client.post("/categories", json={"name": "Electronics"}, headers=auth_header)
        client.post("/categories", json={"name": "Books"}, headers=auth_header)

        resp = client.get("/categories")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 2
        names = [c["name"] for c in data]
        assert "Electronics" in names
        assert "Books" in names

    def test_list_categories_no_auth_required(self, client, auth_header):
        client.post("/categories", json={"name": "Electronics"}, headers=auth_header)
        # No auth header — should still work
        resp = client.get("/categories")
        assert resp.status_code == 200
        assert len(resp.json()) == 1
