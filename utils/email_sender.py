"""
Email Sender - Gmail SMTP
"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Optional


class EmailSender:
    def __init__(self):
        """Initialize email configuration"""
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
        self.sender_email = os.getenv('SENDER_EMAIL')
        self.sender_password = os.getenv('SENDER_APP_PASSWORD')
        self.recipient_email = os.getenv('RECIPIENT_EMAIL')

        if not all([self.sender_email, self.sender_password, self.recipient_email]):
            raise ValueError("Email credentials not configured in .env")

    def send_daily_report(self, html_content: str, subject: Optional[str] = None) -> bool:
        """Send daily stock report email"""
        if subject is None:
            subject = f"📊 Daily Stock Report - {datetime.now().strftime('%B %d, %Y')}"

        try:
            message = MIMEMultipart('alternative')
            message['Subject'] = subject
            message['From'] = self.sender_email
            message['To'] = self.recipient_email

            html_part = MIMEText(html_content, 'html')
            message.attach(html_part)

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(message)

            print(f"✅ Email sent successfully to {self.recipient_email}")
            return True

        except Exception as e:
            print(f"❌ Email sending failed: {e}")
            return False


_email_sender = None

def get_email_sender() -> EmailSender:
    global _email_sender
    if _email_sender is None:
        _email_sender = EmailSender()
    return _email_sender