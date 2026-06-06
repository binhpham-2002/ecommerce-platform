class TestCreateOrder:

    def test_create_order_success(self, client, auth_header):
        resp = client.post(
            "/orders",
            json={
                "items": [
                    {"product_id": 1, "product_name": "Phone", "price": 999.99, "quantity": 1},
                ],
                "shipping_address": "123 Main St",
            },
            headers=auth_header,
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["status"] == "pending"
        assert data["total_amount"] == 999.99
        assert data["shipping_address"] == "123 Main St"
        assert len(data["items"]) == 1

    def test_create_order_multiple_items(self, client, auth_header):
        resp = client.post(
            "/orders",
            json={
                "items": [
                    {"product_id": 1, "product_name": "Phone", "price": 999.99, "quantity": 1},
                    {"product_id": 2, "product_name": "Case", "price": 29.99, "quantity": 2},
                ],
                "shipping_address": "456 Oak Ave",
            },
            headers=auth_header,
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["total_amount"] == 1059.97
        assert len(data["items"]) == 2

    def test_create_order_empty_items(self, client, auth_header):
        resp = client.post(
            "/orders",
            json={"items": [], "shipping_address": "123 Main St"},
            headers=auth_header,
        )
        assert resp.status_code == 400

    def test_create_order_no_auth(self, client):
        resp = client.post(
            "/orders",
            json={"items": [{"product_id": 1, "product_name": "X", "price": 10, "quantity": 1}], "shipping_address": "A"},
        )
        assert resp.status_code == 403


class TestGetOrder:

    def test_get_order_success(self, client, auth_header, sample_order):
        resp = client.get(f"/orders/{sample_order['id']}", headers=auth_header)
        assert resp.status_code == 200
        assert resp.json()["id"] == sample_order["id"]
        assert len(resp.json()["items"]) == 2

    def test_get_order_not_found(self, client, auth_header):
        resp = client.get("/orders/999", headers=auth_header)
        assert resp.status_code == 404

    def test_get_order_no_auth(self, client, sample_order):
        resp = client.get(f"/orders/{sample_order['id']}")
        assert resp.status_code == 403


class TestListOrders:

    def test_list_orders_empty(self, client, auth_header):
        resp = client.get("/orders", headers=auth_header)
        assert resp.status_code == 200
        assert resp.json() == []

    def test_list_orders_with_data(self, client, auth_header):
        for i in range(3):
            client.post(
                "/orders",
                json={"items": [{"product_id": i, "product_name": f"P{i}", "price": 10, "quantity": 1}], "shipping_address": "Addr"},
                headers=auth_header,
            )
        resp = client.get("/orders", headers=auth_header)
        assert len(resp.json()) == 3

    def test_list_orders_pagination(self, client, auth_header):
        for i in range(5):
            client.post(
                "/orders",
                json={"items": [{"product_id": i, "product_name": f"P{i}", "price": 10, "quantity": 1}], "shipping_address": "Addr"},
                headers=auth_header,
            )
        resp = client.get("/orders?skip=0&limit=2", headers=auth_header)
        assert len(resp.json()) == 2


class TestUpdateOrderStatus:

    def test_update_status_success(self, client, auth_header, sample_order):
        resp = client.put(
            f"/orders/{sample_order['id']}/status",
            json={"status": "confirmed"},
            headers=auth_header,
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "confirmed"

    def test_update_status_full_lifecycle(self, client, auth_header, sample_order):
        oid = sample_order["id"]
        for s in ["confirmed", "shipped", "delivered"]:
            resp = client.put(f"/orders/{oid}/status", json={"status": s}, headers=auth_header)
            assert resp.json()["status"] == s

    def test_update_status_invalid(self, client, auth_header, sample_order):
        resp = client.put(
            f"/orders/{sample_order['id']}/status",
            json={"status": "invalid_status"},
            headers=auth_header,
        )
        assert resp.status_code == 400

    def test_update_status_not_found(self, client, auth_header):
        resp = client.put("/orders/999/status", json={"status": "confirmed"}, headers=auth_header)
        assert resp.status_code == 404

    def test_update_status_no_auth(self, client, sample_order):
        resp = client.put(f"/orders/{sample_order['id']}/status", json={"status": "confirmed"})
        assert resp.status_code == 403
