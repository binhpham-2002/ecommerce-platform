class TestGetCart:

    def test_get_cart_empty(self, client, auth_header):
        resp = client.get("/cart", headers=auth_header)
        assert resp.status_code == 200
        data = resp.json()
        assert data["items"] == []
        assert data["total_items"] == 0
        assert data["total_price"] == 0

    def test_get_cart_with_items(self, client, auth_header):
        client.post("/cart/items", json={"product_id": 1, "product_name": "Phone", "price": 999.99, "quantity": 1}, headers=auth_header)
        client.post("/cart/items", json={"product_id": 2, "product_name": "Case", "price": 29.99, "quantity": 2}, headers=auth_header)

        resp = client.get("/cart", headers=auth_header)
        data = resp.json()
        assert len(data["items"]) == 2
        assert data["total_items"] == 3
        assert data["total_price"] == 1059.97

    def test_get_cart_no_auth(self, client):
        resp = client.get("/cart")
        assert resp.status_code == 403


class TestAddItem:

    def test_add_item_success(self, client, auth_header):
        resp = client.post(
            "/cart/items",
            json={"product_id": 1, "product_name": "iPhone 16", "price": 999.99, "quantity": 1},
            headers=auth_header,
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["product_id"] == 1
        assert data["product_name"] == "iPhone 16"
        assert data["price"] == 999.99
        assert data["quantity"] == 1

    def test_add_duplicate_product_increases_quantity(self, client, auth_header):
        client.post("/cart/items", json={"product_id": 1, "product_name": "Phone", "price": 999.99, "quantity": 1}, headers=auth_header)
        resp = client.post("/cart/items", json={"product_id": 1, "product_name": "Phone", "price": 999.99, "quantity": 3}, headers=auth_header)
        assert resp.status_code == 201
        assert resp.json()["quantity"] == 4

    def test_add_item_no_auth(self, client):
        resp = client.post("/cart/items", json={"product_id": 1, "product_name": "Phone", "price": 10, "quantity": 1})
        assert resp.status_code == 403


class TestUpdateItem:

    def test_update_quantity(self, client, auth_header, cart_item):
        resp = client.put(
            f"/cart/items/{cart_item['id']}",
            json={"quantity": 5},
            headers=auth_header,
        )
        assert resp.status_code == 200
        assert resp.json()["quantity"] == 5

    def test_update_item_not_found(self, client, auth_header):
        resp = client.put("/cart/items/999", json={"quantity": 1}, headers=auth_header)
        assert resp.status_code == 404

    def test_update_no_auth(self, client, cart_item):
        resp = client.put(f"/cart/items/{cart_item['id']}", json={"quantity": 1})
        assert resp.status_code == 403


class TestRemoveItem:

    def test_remove_item_success(self, client, auth_header, cart_item):
        resp = client.delete(f"/cart/items/{cart_item['id']}", headers=auth_header)
        assert resp.status_code == 204

        cart = client.get("/cart", headers=auth_header).json()
        assert cart["total_items"] == 0

    def test_remove_item_not_found(self, client, auth_header):
        resp = client.delete("/cart/items/999", headers=auth_header)
        assert resp.status_code == 404


class TestClearCart:

    def test_clear_cart_success(self, client, auth_header):
        client.post("/cart/items", json={"product_id": 1, "product_name": "A", "price": 10, "quantity": 1}, headers=auth_header)
        client.post("/cart/items", json={"product_id": 2, "product_name": "B", "price": 20, "quantity": 1}, headers=auth_header)

        resp = client.delete("/cart", headers=auth_header)
        assert resp.status_code == 204

        cart = client.get("/cart", headers=auth_header).json()
        assert cart["total_items"] == 0

    def test_clear_empty_cart(self, client, auth_header):
        resp = client.delete("/cart", headers=auth_header)
        assert resp.status_code == 204
