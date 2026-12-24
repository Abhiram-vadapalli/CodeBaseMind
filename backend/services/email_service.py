import logging
import smtplib
import ssl

from email.message import EmailMessage
from urllib.parse import urlencode

from backend.config import (
    SMTP_HOST,
    SMTP_PORT,
    SMTP_USERNAME,
    SMTP_PASSWORD,
    SMTP_FROM_EMAIL,
    FRONTEND_URL
)

logger = logging.getLogger(__name__)


def send_email(
    recipient: str,
    subject: str,
    body: str
):

    username = (SMTP_USERNAME or "").strip()
    password = "".join((SMTP_PASSWORD or "").split())
    sender = (SMTP_FROM_EMAIL or "").strip()

    host = SMTP_HOST.strip()
    port = int(SMTP_PORT)

    if not all([username, password, sender]):
        raise RuntimeError(
            "SMTP credentials are not configured."
        )

    message = EmailMessage()

    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = subject

    message.set_content(body)

    context = ssl.create_default_context()

    try:

        logger.info(
            "Connecting to SMTP server %s:%s",
            host,
            port
        )

        # SSL connection for port 465
        if port == 465:

            with smtplib.SMTP_SSL(
                host,
                port,
                context=context,
                timeout=30
            ) as server:

                server.ehlo()

                server.login(
                    username,
                    password
                )

                logger.info(
                    "SMTP authentication successful"
                )

                server.send_message(message)

        # STARTTLS connection for port 587
        else:

            with smtplib.SMTP(
                host,
                port,
                timeout=30
            ) as server:

                server.ehlo()

                server.starttls(
                    context=context
                )

                server.ehlo()

                server.login(
                    username,
                    password
                )

                logger.info(
                    "SMTP authentication successful"
                )

                server.send_message(message)

        logger.info(
            "Email accepted by SMTP server"
        )

        return True

    except Exception as error:

        logger.error(
            "SMTP delivery failed: %s",
            type(error).__name__
        )

        raise


def send_verification_email(
    email: str,
    token: str
):

    query = urlencode({"token": token})

    link = (
        f"{FRONTEND_URL}/verify-email?{query}"
    )

    return send_email(
        email,
        "Verify your CodebaseMind account",
        f"Welcome to CodebaseMind!\n\n"
        f"Verify your email using this link:\n{link}\n\n"
        "If you did not create this account, ignore this email."
    )


def send_password_reset_email(
    email: str,
    token: str
):

    query = urlencode({"token": token})

    link = (
        f"{FRONTEND_URL}/reset-password?{query}"
    )

    return send_email(
        email,
        "Reset your CodebaseMind password",
        f"Reset your password using this link:\n{link}\n\n"
        "If you did not request a password reset, ignore this email."
    )