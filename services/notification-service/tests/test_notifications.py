class TestSendEmail:

    def test_send_email_success(self, client, auth_header, mock_smtp):
        resp = client.post(
            "/notifications/email",
            json={"to": "user@example.com", "subject": "Test", "body": "<p>Hello</p>"},
            headers=auth_header,
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "sent"

    def test_send_email_no_auth(self, client):
        resp = client.post(
            "/notifications/email",
            json={"to": "user@example.com", "subject": "Test", "body": "Hello"},
        )
        assert resp.status_code == 403

    def test_send_email_invalid_email(self, client, auth_header):
        resp = client.post(
            "/notifications/email",
            json={"to": "not-an-email", "subject": "Test", "body": "Hello"},
            headers=auth_header,
        )
        assert resp.status_code == 422


class TestOrderConfirmation:

    def test_order_confirmation_success(self, client, auth_header, mock_smtp):
        resp = client.post(
            "/notifications/order-confirmation",
            json={"to": "user@example.com", "order_id": 1, "total_amount": 99.99},
            headers=auth_header,
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "sent"
        assert "#1" in resp.json()["message"]


class TestShippingUpdate:

    def test_shipping_update_success(self, client, auth_header, mock_smtp):
        resp = client.post(
            "/notifications/shipping-update",
            json={"to": "user@example.com", "order_id": 1, "status": "shipped"},
            headers=auth_header,
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "sent"
