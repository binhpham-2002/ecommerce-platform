class TestCreateProduct:

    def test_create_product_success(self, client, auth_header, category):
        resp = client.post(
            "/products",
            json={
                "name": "iPhone 16",
                "description": "Latest Apple phone",
                "price": 999.99,
                "stock": 50,
                "category_id": category["id"],
                "image_url": "https://example.com/iphone.jpg",
            },
            headers=auth_header,
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == "iPhone 16"
        assert data["price"] == 999.99
        assert data["stock"] == 50
        assert data["category_id"] == category["id"]
        assert data["image_url"] == "https://example.com/iphone.jpg"
        assert data["is_active"] is True
        assert data["updated_at"] is None

    def test_create_product_minimal_fields(self, client, auth_header, category):
        resp = client.post(
            "/products",
            json={"name": "Basic Item", "price": 9.99, "category_id": category["id"]},
            headers=auth_header,
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["stock"] == 0
        assert data["description"] is None
        assert data["image_url"] is None
        assert data["is_active"] is True

    def test_create_product_invalid_category(self, client, auth_header):
        resp = client.post(
            "/products",
            json={"name": "Bad Product", "price": 10, "stock": 1, "category_id": 999},
            headers=auth_header,
        )
        assert resp.status_code == 404
        assert resp.json()["detail"] == "Category not found"

    def test_create_product_no_auth(self, client, category):
        resp = client.post(
            "/products",
            json={"name": "Test", "price": 10, "category_id": category["id"]},
        )
        assert resp.status_code == 403

    def test_create_product_missing_required_fields(self, client, auth_header):
        resp = client.post("/products", json={"name": "No price"}, headers=auth_header)
        assert resp.status_code == 422


class TestGetProduct:

    def test_get_product_success(self, client, product):
        resp = client.get(f"/products/{product['id']}")
        assert resp.status_code == 200
        assert resp.json()["name"] == "iPhone 16"

    def test_get_product_not_found(self, client):
        resp = client.get("/products/999")
        assert resp.status_code == 404
        assert resp.json()["detail"] == "Product not found"

    def test_get_product_no_auth_required(self, client, product):
        # No auth header — public endpoint
        resp = client.get(f"/products/{product['id']}")
        assert resp.status_code == 200


class TestListProducts:

    def test_list_products_empty(self, client):
        resp = client.get("/products")
        assert resp.status_code == 200
        data = resp.json()
        assert data["products"] == []
        assert data["total"] == 0

    def test_list_products_with_data(self, client, auth_header, category):
        for i in range(3):
            client.post(
                "/products",
                json={"name": f"Product {i}", "price": 10.0 + i, "category_id": category["id"]},
                headers=auth_header,
            )
        resp = client.get("/products")
        data = resp.json()
        assert data["total"] == 3
        assert len(data["products"]) == 3

    def test_list_products_pagination(self, client, auth_header, category):
        for i in range(5):
            client.post(
                "/products",
                json={"name": f"Product {i}", "price": 10.0, "category_id": category["id"]},
                headers=auth_header,
            )
        # Page 1
        resp = client.get("/products?skip=0&limit=2")
        data = resp.json()
        assert len(data["products"]) == 2
        assert data["total"] == 5

        # Page 2
        resp = client.get("/products?skip=2&limit=2")
        data = resp.json()
        assert len(data["products"]) == 2
        assert data["total"] == 5

        # Page 3 (last)
        resp = client.get("/products?skip=4&limit=2")
        data = resp.json()
        assert len(data["products"]) == 1
        assert data["total"] == 5

    def test_list_products_filter_by_category(self, client, auth_header):
        # Two categories
        cat1 = client.post("/categories", json={"name": "Electronics"}, headers=auth_header).json()
        cat2 = client.post("/categories", json={"name": "Books"}, headers=auth_header).json()

        client.post("/products", json={"name": "Phone", "price": 500, "category_id": cat1["id"]}, headers=auth_header)
        client.post("/products", json={"name": "Laptop", "price": 1000, "category_id": cat1["id"]}, headers=auth_header)
        client.post("/products", json={"name": "Novel", "price": 15, "category_id": cat2["id"]}, headers=auth_header)

        resp = client.get(f"/products?category_id={cat1['id']}")
        data = resp.json()
        assert data["total"] == 2
        assert all(p["category_id"] == cat1["id"] for p in data["products"])

        resp = client.get(f"/products?category_id={cat2['id']}")
        data = resp.json()
        assert data["total"] == 1

    def test_list_products_search(self, client, auth_header, category):
        client.post("/products", json={"name": "iPhone 16", "price": 999, "category_id": category["id"]}, headers=auth_header)
        client.post("/products", json={"name": "Samsung Galaxy", "price": 849, "category_id": category["id"]}, headers=auth_header)
        client.post("/products", json={"name": "iPhone 15", "price": 799, "category_id": category["id"]}, headers=auth_header)

        resp = client.get("/products?search=iphone")
        data = resp.json()
        assert data["total"] == 2
        assert all("iPhone" in p["name"] for p in data["products"])

    def test_list_products_search_case_insensitive(self, client, auth_header, category):
        client.post("/products", json={"name": "MacBook Pro", "price": 1999, "category_id": category["id"]}, headers=auth_header)

        resp = client.get("/products?search=macbook")
        assert resp.json()["total"] == 1

        resp = client.get("/products?search=MACBOOK")
        assert resp.json()["total"] == 1

    def test_list_products_combined_filters(self, client, auth_header):
        cat1 = client.post("/categories", json={"name": "Electronics"}, headers=auth_header).json()
        cat2 = client.post("/categories", json={"name": "Books"}, headers=auth_header).json()

        client.post("/products", json={"name": "iPhone 16", "price": 999, "category_id": cat1["id"]}, headers=auth_header)
        client.post("/products", json={"name": "iPhone Case", "price": 29, "category_id": cat1["id"]}, headers=auth_header)
        client.post("/products", json={"name": "iPhone Guide Book", "price": 19, "category_id": cat2["id"]}, headers=auth_header)

        resp = client.get(f"/products?search=iphone&category_id={cat1['id']}")
        data = resp.json()
        assert data["total"] == 2
        assert all(p["category_id"] == cat1["id"] for p in data["products"])


class TestUpdateProduct:

    def test_update_product_partial(self, client, auth_header, product):
        resp = client.put(
            f"/products/{product['id']}",
            json={"price": 899.99, "stock": 45},
            headers=auth_header,
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["price"] == 899.99
        assert data["stock"] == 45
        # Unchanged fields preserved
        assert data["name"] == "iPhone 16"
        assert data["updated_at"] is not None

    def test_update_product_all_fields(self, client, auth_header, product, category):
        resp = client.put(
            f"/products/{product['id']}",
            json={
                "name": "iPhone 16 Pro",
                "description": "Pro version",
                "price": 1199.99,
                "stock": 25,
                "category_id": category["id"],
                "image_url": "https://example.com/pro.jpg",
                "is_active": False,
            },
            headers=auth_header,
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "iPhone 16 Pro"
        assert data["is_active"] is False

    def test_update_product_not_found(self, client, auth_header):
        resp = client.put(
            "/products/999",
            json={"price": 100},
            headers=auth_header,
        )
        assert resp.status_code == 404

    def test_update_product_invalid_category(self, client, auth_header, product):
        resp = client.put(
            f"/products/{product['id']}",
            json={"category_id": 999},
            headers=auth_header,
        )
        assert resp.status_code == 404
        assert resp.json()["detail"] == "Category not found"

    def test_update_product_no_auth(self, client, product):
        resp = client.put(f"/products/{product['id']}", json={"price": 100})
        assert resp.status_code == 403


class TestDeleteProduct:

    def test_delete_product_success(self, client, auth_header, product):
        resp = client.delete(f"/products/{product['id']}", headers=auth_header)
        assert resp.status_code == 204

        # Verify it's gone
        resp = client.get(f"/products/{product['id']}")
        assert resp.status_code == 404

    def test_delete_product_not_found(self, client, auth_header):
        resp = client.delete("/products/999", headers=auth_header)
        assert resp.status_code == 404

    def test_delete_product_no_auth(self, client, product):
        resp = client.delete(f"/products/{product['id']}")
        assert resp.status_code == 403
