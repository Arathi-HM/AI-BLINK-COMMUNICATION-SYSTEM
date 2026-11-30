"""EyeSpeak AI - SMTP Diagnostic and Test Email Utility.

Run:
    python test_smtp.py [recipient@example.com]
"""

import os
from pathlib import Path
import smtplib
import sys
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from dotenv import load_dotenv

# Load .env
env_path = Path(__file__).resolve().parent / ".env"
if not env_path.exists():
    env_path = Path(__file__).resolve().parent / "backend" / ".env"
load_dotenv(dotenv_path=env_path)

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com").strip()
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USERNAME = os.getenv("SMTP_USERNAME", "").strip()
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "").strip()
SMTP_FROM_NAME = os.getenv("SMTP_FROM_NAME", "EyeSpeak AI").strip()

print("=" * 65)
print("  EYESPEAK AI - GMAIL SMTP CONFIGURATION DIAGNOSTICS")
print("=" * 65)
print(f"SMTP Host:      {SMTP_HOST}:{SMTP_PORT}")
print(f"SMTP Username:  {SMTP_USERNAME if SMTP_USERNAME else '[NOT SET]'}")
print(f"SMTP Password:  {'[SET (hidden for security)]' if SMTP_PASSWORD else '[NOT SET]'}")
print(f"From Name:      {SMTP_FROM_NAME}")
print("=" * 65)

if not SMTP_USERNAME or not SMTP_PASSWORD or "YOUR_GMAIL" in SMTP_USERNAME or "YOUR_GMAIL" in SMTP_PASSWORD:
    print("\n[ERROR] SMTP credentials are not configured.")
    print("Please edit your .env file and set:")
    print("  SMTP_USERNAME=your.actual.email@gmail.com")
    print("  SMTP_PASSWORD=your_16_letter_app_password\n")
    sys.exit(1)

recipient = sys.argv[1].strip() if len(sys.argv) > 1 else SMTP_USERNAME

print(f"\n[1/4] Connecting to {SMTP_HOST}:{SMTP_PORT}...")
try:
    if SMTP_PORT == 465:
        server = smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=15)
    else:
        server = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15)
    server.ehlo()
    print("      Connection established.")
except Exception as e:
    print(f"\n[FAIL] Could not connect to {SMTP_HOST}:{SMTP_PORT}: {e}")
    sys.exit(1)

print("[2/4] Initializing STARTTLS encryption...")
try:
    if SMTP_PORT != 465:
        server.starttls()
        server.ehlo()
    print("      STARTTLS active.")
except Exception as e:
    print(f"\n[FAIL] TLS handshake failed: {e}")
    server.close()
    sys.exit(1)

print(f"[3/4] Authenticating with Gmail ({SMTP_USERNAME})...")
try:
    server.login(SMTP_USERNAME, SMTP_PASSWORD)
    print("      Authentication SUCCESSFUL!")
except smtplib.SMTPAuthenticationError as e:
    print(f"\n[FAIL] SMTP Authentication Error: {e}")
    print("\nTroubleshooting Tips:")
    print("  1. Make sure 2-Step Verification is ON in your Google Account.")
    print("  2. Generate a 16-character App Password at: https://myaccount.google.com/apppasswords")
    print("  3. Do NOT use your regular Gmail login password.")
    server.close()
    sys.exit(1)
except Exception as e:
    print(f"\n[FAIL] Authentication failed: {e}")
    server.close()
    sys.exit(1)

print(f"[4/4] Sending test message to {recipient}...")
try:
    msg = MIMEMultipart("alternative")
    msg["Subject"] = "EyeSpeak AI - SMTP Diagnostic Test"
    msg["From"] = f"{SMTP_FROM_NAME} <{SMTP_USERNAME}>"
    msg["To"] = recipient

    html = f"""
    <div style="font-family: Arial, sans-serif; max-width: 500px; margin: 0 auto; padding: 20px; border: 1px solid #e2e8f0; border-radius: 12px;">
      <h2 style="color: #0369a1; margin-top: 0;">EyeSpeak AI SMTP Test</h2>
      <p>Congratulations! Your Gmail SMTP configuration is working correctly.</p>
      <div style="background-color: #f0fdf4; border: 1px solid #bbf7d0; padding: 12px; border-radius: 8px; color: #166534; font-weight: bold;">
        All SMTP OTP emails will now be delivered successfully.
      </div>
      <p style="font-size: 11px; color: #64748b; margin-top: 20px;">EyeSpeak AI Hospital Assistive Communication</p>
    </div>
    """
    msg.attach(MIMEText("EyeSpeak AI SMTP Test: Your Gmail SMTP configuration is working properly.", "plain"))
    msg.attach(MIMEText(html, "html"))

    server.sendmail(SMTP_USERNAME, [recipient], msg.as_string())
    server.quit()
    print(f"\n[SUCCESS] Test email dispatched successfully to {recipient}!")
    print("Check your inbox/spam folder to verify delivery.\n")
except Exception as e:
    print(f"\n[FAIL] Failed to dispatch test email: {e}")
    sys.exit(1)
