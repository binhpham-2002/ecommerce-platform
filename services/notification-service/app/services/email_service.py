import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from app.core.config import FROM_EMAIL, SMTP_HOST, SMTP_PASSWORD, SMTP_PORT, SMTP_USER

logger = logging.getLogger(__name__)


def send_email(to: str, subject: str, body: str) -> bool:
    """Send an email via SMTP. Returns True on success, False on failure."""
    msg = MIMEMultipart()
    msg["From"] = FROM_EMAIL
    msg["To"] = to
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "html"))

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.sendmail(FROM_EMAIL, to, msg.as_string())
        logger.info(f"Email sent to {to}: {subject}")
        return True
    except Exception as e:
        logger.error(f"Failed to send email to {to}: {e}")
        return False


def send_order_confirmation(to: str, order_id: int, total_amount: float) -> bool:
    subject = f"Order Confirmation - Order #{order_id}"
    body = f"""
    <h2>Order Confirmed!</h2>
    <p>Your order <strong>#{order_id}</strong> has been placed successfully.</p>
    <p>Total Amount: <strong>${total_amount:.2f}</strong></p>
    <p>Thank you for your purchase!</p>
    """
    return send_email(to, subject, body)


def send_shipping_update(to: str, order_id: int, status: str) -> bool:
    subject = f"Shipping Update - Order #{order_id}"
    body = f"""
    <h2>Shipping Update</h2>
    <p>Your order <strong>#{order_id}</strong> status has been updated to: <strong>{status}</strong></p>
    """
    return send_email(to, subject, body)
