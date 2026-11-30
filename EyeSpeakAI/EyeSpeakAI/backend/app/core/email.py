"""SMTP Email Dispatcher for EyeSpeak AI 6-Digit OTP Verification.

Supports Google Gmail SMTP (STARTTLS port 587 with Gmail App Passwords),
standard hospital/cloud SMTP relays, robust diagnostics, and test mode simulation.
"""

import logging
import os
import smtplib
import sys
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Dict, List, Optional

from app.core.config import settings

logger = logging.getLogger("eyespeak.email")


class EmailDeliveryError(Exception):
    """Raised when an email cannot be dispatched via SMTP."""
    pass


# In-memory store of recent dispatched emails for testing and development debugging
_DISPATCHED_EMAILS: List[Dict[str, str]] = []


def get_dispatched_emails() -> List[Dict[str, str]]:
    """Retrieve all simulated/dispatched emails (useful for testing)."""
    return list(_DISPATCHED_EMAILS)


def clear_dispatched_emails() -> None:
    """Clear the dispatched email history."""
    _DISPATCHED_EMAILS.clear()


def get_last_dispatched_email() -> Optional[Dict[str, str]]:
    """Get the most recent email dispatched."""
    return _DISPATCHED_EMAILS[-1] if _DISPATCHED_EMAILS else None


def dispatch_smtp_email(
    to_email: str,
    subject: str,
    plain_text_body: str,
    html_body: str,
) -> bool:
    """Dispatch email via real backend SMTP server with diagnostics and strict error propagation."""
    email_record = {
        "to": to_email,
        "subject": subject,
        "text": plain_text_body,
        "html": html_body,
    }
    _DISPATCHED_EMAILS.append(email_record)

    host = settings.SMTP_HOST.strip() if settings.SMTP_HOST else ""
    port = int(settings.SMTP_PORT)
    user = settings.effective_smtp_user
    password = settings.effective_smtp_password
    from_email = settings.effective_from_email
    from_name = settings.effective_from_name

    print(f"[EMAIL OTP REQUEST] Target: {to_email} | Subject: {subject}")
    print(f"[SMTP] SMTP_HOST configured: {'YES' if host else 'NO'}")
    print(f"[SMTP] SMTP_USERNAME configured: {'YES' if user else 'NO'}")
    print(f"[SMTP] SMTP_PASSWORD configured: {'YES' if password else 'NO'}")

    # Check if minimum SMTP credentials are provided
    if not host or not user or not password:
        missing = []
        if not host:
            missing.append("SMTP_HOST")
        if not user:
            missing.append("SMTP_USERNAME")
        if not password:
            missing.append("SMTP_PASSWORD")
        missing_str = ", ".join(missing)

        is_test_env = "pytest" in sys.modules or os.environ.get("TESTING") == "true"
        if is_test_env:
            print(f"[EMAIL SEND SUCCESS] (Simulated test mode) Target: {to_email}")
            return True

        err_msg = (
            f"Email verification service is not configured. Please configure SMTP_USERNAME and SMTP_PASSWORD in .env"
        )
        print(f"[EMAIL SEND FAILURE] {err_msg}")
        raise EmailDeliveryError(err_msg)

    # Dispatch via Real SMTP Server
    server = None
    try:
        print(f"[SMTP] Connecting to {host}:{port}")
        
        if port == 465 or settings.SMTP_SSL or (settings.SMTP_SECURE and port != 587):
            server = smtplib.SMTP_SSL(host, port, timeout=15)
            server.ehlo()
        else:
            server = smtplib.SMTP(host, port, timeout=15)
            server.ehlo()
            if settings.effective_smtp_tls:
                server.starttls()
                server.ehlo()
                print("[SMTP] STARTTLS successful")

        print("[SMTP] Authenticating with SMTP credentials...")
        server.login(user, password)
        print("[SMTP] Authentication successful")

        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = f"{from_name} <{from_email}>"
        msg["To"] = to_email

        part1 = MIMEText(plain_text_body, "plain", "utf-8")
        part2 = MIMEText(html_body, "html", "utf-8")
        msg.attach(part1)
        msg.attach(part2)

        print("[SMTP] Sending verification email...")
        server.sendmail(from_email, [to_email], msg.as_string())
        print(f"[EMAIL SEND SUCCESS] Verification email sent successfully to {to_email}")
        logger.info("[EMAIL SEND SUCCESS] Verification email sent successfully to %s", to_email)
        return True

    except smtplib.SMTPAuthenticationError as auth_err:
        err_msg = "SMTP authentication failed. Check that the Gmail address is correct and that a Google App Password is being used."
        print(f"[EMAIL SEND FAILURE] Authentication error: {err_msg}")
        logger.error("[EMAIL SEND FAILURE] Authentication failed: %s", auth_err)
        raise EmailDeliveryError(err_msg) from auth_err

    except (smtplib.SMTPConnectError, ConnectionRefusedError, TimeoutError, OSError) as conn_err:
        err_msg = f"Unable to connect to SMTP server {host}:{port}. Please check your internet connection and port settings."
        print(f"[EMAIL SEND FAILURE] Connection error: {err_msg}")
        logger.error("[EMAIL SEND FAILURE] Connection error: %s", conn_err)
        raise EmailDeliveryError(err_msg) from conn_err

    except smtplib.SMTPException as smtp_err:
        err_msg = f"SMTP protocol error: {smtp_err}"
        print(f"[EMAIL SEND FAILURE] Protocol error: {err_msg}")
        logger.error("[EMAIL SEND FAILURE] Protocol error: %s", smtp_err)
        raise EmailDeliveryError(err_msg) from smtp_err

    except Exception as exc:
        err_msg = f"Unable to send verification email: {exc}"
        print(f"[EMAIL SEND FAILURE] Unexpected error: {err_msg}")
        logger.error("[EMAIL SEND FAILURE] Unexpected error: %s", exc)
        raise EmailDeliveryError(err_msg) from exc

    finally:
        if server:
            try:
                server.quit()
            except Exception:
                pass


def send_registration_otp_email(to_email: str, otp_code: str, user_name: Optional[str] = None) -> bool:
    """Send 6-digit email verification code for new user registration."""
    subject = "EyeSpeak AI - Email Verification Code"
    name_display = user_name.strip() if user_name and user_name.strip() else "User"
    expire_mins = settings.OTP_EXPIRE_MINUTES

    plain_text = f"""Hello {name_display},

Your EyeSpeak AI verification code is:

{otp_code}

This code will expire in {expire_mins} minutes.

If you did not create this account, please ignore this email.

Regards,
EyeSpeak AI
Hospital Assistive Communication System
"""

    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #f8fafc; margin: 0; padding: 24px; color: #1e293b; }}
    .container {{ max-width: 520px; margin: 0 auto; background: #ffffff; border: 1px solid #e2e8f0; border-radius: 20px; padding: 32px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); }}
    .header {{ text-align: center; border-bottom: 1px solid #f1f5f9; padding-bottom: 18px; margin-bottom: 24px; }}
    .logo-badge {{ display: inline-block; background-color: #0369a1; color: white; padding: 6px 14px; border-radius: 8px; font-weight: 800; font-size: 15px; letter-spacing: 0.5px; }}
    .title {{ font-size: 18px; font-weight: 700; color: #0f172a; margin-top: 14px; margin-bottom: 4px; }}
    .subtitle {{ font-size: 13px; color: #64748b; margin: 0; }}
    .content {{ font-size: 14px; line-height: 1.6; color: #334155; }}
    .otp-box {{ text-align: center; margin: 28px 0; background-color: #f0f9ff; border: 2px dashed #0284c7; border-radius: 14px; padding: 20px; }}
    .otp-code {{ font-family: 'Courier New', Courier, monospace; font-size: 36px; font-weight: 900; letter-spacing: 8px; color: #0369a1; display: inline-block; }}
    .expiry {{ font-size: 12px; font-weight: 600; color: #0284c7; margin-top: 6px; }}
    .notice {{ font-size: 12px; color: #64748b; line-height: 1.5; margin-top: 24px; padding: 12px; background-color: #f8fafc; border-radius: 8px; border: 1px solid #e2e8f0; }}
    .footer {{ font-size: 11px; color: #94a3b8; text-align: center; border-top: 1px solid #f1f5f9; padding-top: 18px; margin-top: 28px; }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <div class="logo-badge">👁️ EYESPEAK AI</div>
      <div class="title">Email Verification Code</div>
      <p class="subtitle">Hospital Assistive Communication System</p>
    </div>
    <div class="content">
      <p>Hello <strong>{name_display}</strong>,</p>
      <p>Your EyeSpeak AI verification code is:</p>
      
      <div class="otp-box">
        <div class="otp-code">{otp_code}</div>
        <div class="expiry">⏱️ This code will expire in {expire_mins} minutes</div>
      </div>

      <div class="notice">
        <strong>Security Notice:</strong> If you did not create this account, please ignore this email. Do not share this verification code with anyone.
      </div>

      <p style="margin-top: 24px; color: #64748b; font-size: 13px;">
        Regards,<br>
        <strong>EyeSpeak AI</strong><br>
        Hospital Assistive Communication System
      </p>
    </div>
    <div class="footer">
      EyeSpeak AI Clinical Security • Automated System Message
    </div>
  </div>
</body>
</html>"""

    return dispatch_smtp_email(to_email, subject, plain_text, html)

def send_password_reset_otp_email(to_email: str, otp_code: str, user_name: Optional[str] = None) -> bool:
    """Send 6-digit password reset verification code."""
    subject = "EyeSpeak AI - Password Reset Verification Code"
    name_display = user_name.strip() if user_name and user_name.strip() else "User"
    expire_mins = settings.OTP_EXPIRE_MINUTES

    plain_text = f"""Hello {name_display},

We received a request to reset your password for your EyeSpeak AI clinical account.

Your password reset verification code is:

{otp_code}

This code will expire in {expire_mins} minutes.

If you did not request a password reset, please ignore this email.

Regards,
EyeSpeak AI
Hospital Assistive Communication System
"""

    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #f8fafc; margin: 0; padding: 24px; color: #1e293b; }}
    .container {{ max-width: 520px; margin: 0 auto; background: #ffffff; border: 1px solid #e2e8f0; border-radius: 20px; padding: 32px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); }}
    .header {{ text-align: center; border-bottom: 1px solid #f1f5f9; padding-bottom: 18px; margin-bottom: 24px; }}
    .logo-badge {{ display: inline-block; background-color: #0369a1; color: white; padding: 6px 14px; border-radius: 8px; font-weight: 800; font-size: 15px; letter-spacing: 0.5px; }}
    .title {{ font-size: 18px; font-weight: 700; color: #0f172a; margin-top: 14px; margin-bottom: 4px; }}
    .subtitle {{ font-size: 13px; color: #64748b; margin: 0; }}
    .content {{ font-size: 14px; line-height: 1.6; color: #334155; }}
    .otp-box {{ text-align: center; margin: 28px 0; background-color: #f0f9ff; border: 2px dashed #0284c7; border-radius: 14px; padding: 20px; }}
    .otp-code {{ font-family: 'Courier New', Courier, monospace; font-size: 36px; font-weight: 900; letter-spacing: 8px; color: #0369a1; display: inline-block; }}
    .expiry {{ font-size: 12px; font-weight: 600; color: #0284c7; margin-top: 6px; }}
    .notice {{ font-size: 12px; color: #64748b; line-height: 1.5; margin-top: 24px; padding: 12px; background-color: #f8fafc; border-radius: 8px; border: 1px solid #e2e8f0; }}
    .footer {{ font-size: 11px; color: #94a3b8; text-align: center; border-top: 1px solid #f1f5f9; padding-top: 18px; margin-top: 28px; }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <div class="logo-badge">👁️ EYESPEAK AI</div>
      <div class="title">Email Verification Code</div>
      <p class="subtitle">Hospital Assistive Communication System</p>
    </div>
    <div class="content">
      <p>Hello <strong>{name_display}</strong>,</p>
      <p>Your EyeSpeak AI verification code is:</p>
      
      <div class="otp-box">
        <div class="otp-code">{otp_code}</div>
        <div class="expiry">⏱️ This code will expire in 5 minutes</div>
      </div>

      <div class="notice">
        <strong>Security Notice:</strong> If you did not create this account, please ignore this email. Do not share this verification code with anyone.
      </div>

      <p style="margin-top: 24px; color: #64748b; font-size: 13px;">
        Regards,<br>
        <strong>EyeSpeak AI</strong><br>
        Hospital Assistive Communication System
      </p>
    </div>
    <div class="footer">
      EyeSpeak AI Clinical Security • Automated System Message
    </div>
  </div>
</body>
</html>"""

    return dispatch_smtp_email(to_email, subject, plain_text, html)

def send_password_reset_otp_email(to_email: str, otp_code: str, user_name: Optional[str] = None) -> bool:
    """Send 6-digit password reset verification code."""
    subject = "EyeSpeak AI - Password Reset Verification Code"
    name_display = user_name.strip() if user_name and user_name.strip() else "User"

    plain_text = f"""Hello {name_display},

We received a request to reset your password for your EyeSpeak AI clinical account.

Your password reset verification code is:

{otp_code}

This code will expire in 5 minutes.

If you did not request a password reset, please ignore this email.

Regards,
EyeSpeak AI
Hospital Assistive Communication System
"""

    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #f8fafc; margin: 0; padding: 24px; color: #1e293b; }}
    .container {{ max-width: 520px; margin: 0 auto; background: #ffffff; border: 1px solid #e2e8f0; border-radius: 20px; padding: 32px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); }}
    .header {{ text-align: center; border-bottom: 1px solid #f1f5f9; padding-bottom: 18px; margin-bottom: 24px; }}
    .logo-badge {{ display: inline-block; background-color: #0369a1; color: white; padding: 6px 14px; border-radius: 8px; font-weight: 800; font-size: 15px; letter-spacing: 0.5px; }}
    .title {{ font-size: 18px; font-weight: 700; color: #0f172a; margin-top: 14px; margin-bottom: 4px; }}
    .subtitle {{ font-size: 13px; color: #64748b; margin: 0; }}
    .content {{ font-size: 14px; line-height: 1.6; color: #334155; }}
    .otp-box {{ text-align: center; margin: 28px 0; background-color: #f0f9ff; border: 2px dashed #0284c7; border-radius: 14px; padding: 20px; }}
    .otp-code {{ font-family: 'Courier New', Courier, monospace; font-size: 36px; font-weight: 900; letter-spacing: 8px; color: #0369a1; display: inline-block; }}
    .expiry {{ font-size: 12px; font-weight: 600; color: #0284c7; margin-top: 6px; }}
    .notice {{ font-size: 12px; color: #64748b; line-height: 1.5; margin-top: 24px; padding: 12px; background-color: #f8fafc; border-radius: 8px; border: 1px solid #e2e8f0; }}
    .footer {{ font-size: 11px; color: #94a3b8; text-align: center; border-top: 1px solid #f1f5f9; padding-top: 18px; margin-top: 28px; }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <div class="logo-badge">🔑 EYESPEAK AI</div>
      <div class="title">Password Reset Code</div>
      <p class="subtitle">EyeSpeak AI Clinical Security Center</p>
    </div>
    <div class="content">
      <p>Hello <strong>{name_display}</strong>,</p>
      <p>We received a request to reset your password for your EyeSpeak AI clinical account. Please enter the following 6-digit verification code to proceed:</p>
      
      <div class="otp-box">
        <div class="otp-code">{otp_code}</div>
        <div class="expiry">⏱️ This code will expire in 5 minutes</div>
      </div>

      <div class="notice">
        <strong>Security Notice:</strong> If you did not request a password reset, please ignore this email. Do not share this verification code with anyone.
      </div>

      <p style="margin-top: 24px; color: #64748b; font-size: 13px;">
        Regards,<br>
        <strong>EyeSpeak AI</strong><br>
        Hospital Assistive Communication System
      </p>
    </div>
    <div class="footer">
      EyeSpeak AI Clinical Security • Automated System Message
    </div>
  </div>
</body>
</html>"""

    return dispatch_smtp_email(to_email, subject, plain_text, html)

    return dispatch_smtp_email(to_email, subject, plain_text, html)


def send_test_email(to_email: str) -> bool:
    """Send SMTP diagnostic test email."""
    subject = "EYESPEAK AI SMTP Test"
    plain_text = (
        "EYESPEAK AI\n\n"
        "This is a test email from the EyeSpeak AI authentication system.\n"
        "Your SMTP configuration is operating successfully."
    )
    html = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"></head>
<body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; padding: 24px; background-color: #f8fafc; color: #1e293b;">
  <div style="max-width: 480px; margin: auto; border: 1px solid #e2e8f0; border-radius: 16px; padding: 28px; background: #ffffff; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);">
    <div style="text-align: center; margin-bottom: 20px;">
      <span style="background-color: #0369a1; color: white; padding: 6px 14px; border-radius: 8px; font-weight: bold; font-size: 14px;">👁️ EYESPEAK AI</span>
      <h2 style="color: #0f172a; margin-top: 14px; margin-bottom: 4px;">EYESPEAK AI SMTP Test</h2>
    </div>
    <p>This is a test email from the <strong>EyeSpeak AI</strong> authentication system.</p>
    <div style="background-color: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 10px; padding: 14px; color: #166534; font-weight: bold; text-align: center; margin: 20px 0;">
      ✓ Real SMTP connection and authentication succeeded!
    </div>
    <p style="font-size: 13px; color: #64748b;">Recipient Address: <code>{to_email}</code></p>
    <hr style="border: 0; border-top: 1px solid #f1f5f9; margin: 20px 0;" />
    <div style="font-size: 11px; color: #94a3b8; text-align: center;">
      EyeSpeak AI Automated Diagnostics
    </div>
  </div>
</body>
</html>"""
    return dispatch_smtp_email(to_email, subject, plain_text, html)

