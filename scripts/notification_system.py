"""
Notification System
Sends notifications on completion, errors, and important events
"""

import logging
import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

logger = logging.getLogger(__name__)


class NotificationSystem:
    """System for sending notifications"""
    
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.notifications_sent = []
    
    def send_email_notification(self, subject: str, body: str, recipients: List[str]):
        """Send email notification"""
        if not self.config.get('email_enabled', False):
            logger.debug("Email notifications disabled")
            return False
        
        try:
            smtp_server = self.config.get('smtp_server', 'smtp.gmail.com')
            smtp_port = self.config.get('smtp_port', 587)
            sender_email = self.config.get('sender_email')
            sender_password = self.config.get('sender_password')
            
            if not sender_email or not sender_password:
                logger.warning("Email credentials not configured")
                return False
            
            msg = MIMEMultipart()
            msg['From'] = sender_email
            msg['To'] = ', '.join(recipients)
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'html'))
            
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)
            server.quit()
            
            logger.info(f"✓ Email notification sent to {len(recipients)} recipients")
            return True
            
        except Exception as e:
            logger.error(f"Email notification failed: {str(e)}")
            return False
    
    def send_webhook_notification(self, url: str, data: Dict):
        """Send webhook notification"""
        try:
            import requests
            
            response = requests.post(url, json=data, timeout=10)
            response.raise_for_status()
            
            logger.info(f"✓ Webhook notification sent to {url}")
            return True
            
        except Exception as e:
            logger.error(f"Webhook notification failed: {str(e)}")
            return False
    
    def notify_completion(self, execution_data: Dict):
        """Notify on system completion"""
        subject = "Tower Location System - Execution Complete"
        body = f"""
        <h2>Tower Location System Execution Complete</h2>
        <p><strong>Status:</strong> Success</p>
        <p><strong>Towers Processed:</strong> {execution_data.get('towers_processed', 0):,}</p>
        <p><strong>Execution Time:</strong> {execution_data.get('duration', 0):.2f} seconds</p>
        <p><strong>Completed:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        """
        
        recipients = self.config.get('notification_recipients', [])
        if recipients:
            self.send_email_notification(subject, body, recipients)
    
    def notify_error(self, error_data: Dict):
        """Notify on errors"""
        subject = "Tower Location System - Error Alert"
        body = f"""
        <h2>Tower Location System Error</h2>
        <p><strong>Error:</strong> {error_data.get('error', 'Unknown error')}</p>
        <p><strong>Step:</strong> {error_data.get('step', 'Unknown')}</p>
        <p><strong>Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        """
        
        recipients = self.config.get('error_recipients', [])
        if recipients:
            self.send_email_notification(subject, body, recipients)
    
    def notify_health_alert(self, health_data: Dict):
        """Notify on health issues"""
        if health_data.get('overall_score', 100) < 70:
            subject = "Tower Location System - Health Alert"
            body = f"""
            <h2>Data Health Alert</h2>
            <p><strong>Health Score:</strong> {health_data.get('overall_score', 0)}/100</p>
            <p><strong>Status:</strong> {health_data.get('status', 'Unknown')}</p>
            <p><strong>Issues Found:</strong> {health_data.get('total_issues', 0)}</p>
            """
            
            recipients = self.config.get('health_alert_recipients', [])
            if recipients:
                self.send_email_notification(subject, body, recipients)

