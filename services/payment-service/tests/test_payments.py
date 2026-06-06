class TestCreatePayment:

    def test_create_payment_success(self, client, auth_header, mock_stripe):
        resp = client.post(
            "/payments",
            json={"order_id": 1, "amount": 99.99, "currency": "usd"},
            headers=auth_header,
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["stripe_payment_intent_id"].startswith("pi_test_")
        assert "client_secret" in data
        assert data["payment_id"] >= 1

        # Verify Stripe was called with correct amount in cents
        mock_stripe.assert_called_once()
        call_kwargs = mock_stripe.call_args[1]
        assert call_kwargs["amount"] == 9999
        assert call_kwargs["currency"] == "usd"

    def test_create_payment_no_auth(self, client, mock_stripe):
        resp = client.post("/payments", json={"order_id": 1, "amount": 10})
        assert resp.status_code == 403


class TestGetPayment:

    def test_get_payment_success(self, client, auth_header, mock_stripe):
        create_resp = client.post(
            "/payments",
            json={"order_id": 1, "amount": 50.00},
            headers=auth_header,
        )
        payment_id = create_resp.json()["payment_id"]

        resp = client.get(f"/payments/{payment_id}", headers=auth_header)
        assert resp.status_code == 200
        assert resp.json()["order_id"] == 1
        assert resp.json()["amount"] == 50.0
        assert resp.json()["status"] == "pending"

    def test_get_payment_not_found(self, client, auth_header):
        resp = client.get("/payments/999", headers=auth_header)
        assert resp.status_code == 404


class TestListPayments:

    def test_list_payments_empty(self, client, auth_header):
        resp = client.get("/payments", headers=auth_header)
        assert resp.status_code == 200
        assert resp.json() == []

    def test_list_payments_with_data(self, client, auth_header, mock_stripe):
        client.post("/payments", json={"order_id": 1, "amount": 10}, headers=auth_header)
        client.post("/payments", json={"order_id": 2, "amount": 20}, headers=auth_header)

        resp = client.get("/payments", headers=auth_header)
        assert len(resp.json()) == 2


class TestWebhook:

    def test_webhook_payment_succeeded(self, client, auth_header, mock_stripe):
        create_resp = client.post(
            "/payments",
            json={"order_id": 1, "amount": 100},
            headers=auth_header,
        )
        payment_id = create_resp.json()["payment_id"]
        intent_id = create_resp.json()["stripe_payment_intent_id"]

        resp = client.post("/webhooks/stripe", json={
            "type": "payment_intent.succeeded",
            "data": {"object": {"id": intent_id}},
        })
        assert resp.status_code == 200

        payment = client.get(f"/payments/{payment_id}", headers=auth_header).json()
        assert payment["status"] == "completed"

    def test_webhook_payment_failed(self, client, auth_header, mock_stripe):
        create_resp = client.post("/payments", json={"order_id": 1, "amount": 100}, headers=auth_header)
        intent_id = create_resp.json()["stripe_payment_intent_id"]

        resp = client.post("/webhooks/stripe", json={
            "type": "payment_intent.payment_failed",
            "data": {"object": {"id": intent_id}},
        })
        assert resp.status_code == 200

    def test_webhook_unknown_intent(self, client):
        resp = client.post("/webhooks/stripe", json={
            "type": "payment_intent.succeeded",
            "data": {"object": {"id": "pi_unknown"}},
        })
        assert resp.status_code == 200  # Gracefully ignored
