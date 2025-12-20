"""
ML Market Intelligence - Notification System
Sends notifications via email, webhook, or other channels.
"""

import sys
import os
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

class NotificationSystem:
    """Notification system for alerts and reports."""
    
    def __init__(self, config_path: Path = None):
        self.base_dir = Path(__file__).parent
        self.data_dir = project_root / "data" / "ml_market_intelligence"
        self.config_dir = self.data_dir / "notifications"
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        if config_path is None:
            config_path = self.config_dir / "notification_config.json"
        
        self.config_path = config_path
        self.config = self.load_config()
        self.log_file = self.config_dir / "notification_log.json"
        self.logs = self.load_logs()
    
    def load_config(self) -> Dict[str, Any]:
        """Load notification configuration."""
        default_config = {
            "email": {
                "enabled": False,
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "username": None,
                "password": None,
                "from_address": None,
                "to_addresses": []
            },
            "webhook": {
                "enabled": False,
                "urls": []
            },
            "slack": {
                "enabled": False,
                "webhook_url": None
            },
            "telegram": {
                "enabled": False,
                "bot_token": None,
                "chat_id": None
            }
        }
        
        if self.config_path.exists():
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    user_config = json.load(f)
                    default_config.update(user_config)
            except Exception as e:
                print(f"⚠️  Error loading config: {e}. Using defaults.")
        
        return default_config
    
    def save_config(self):
        """Save notification configuration."""
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
    
    def load_logs(self) -> List[Dict[str, Any]]:
        """Load notification logs."""
        if self.log_file.exists():
            try:
                with open(self.log_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []
    
    def save_logs(self):
        """Save notification logs."""
        with open(self.log_file, "w", encoding="utf-8") as f:
            json.dump(self.logs[-100:], f, indent=2, ensure_ascii=False)
    
    def log_notification(self, channel: str, status: str, message: str, error: str = ""):
        """Log notification attempt."""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "channel": channel,
            "status": status,
            "message": message[:200],
            "error": error[:200] if error else ""
        }
        self.logs.append(log_entry)
        self.save_logs()
    
    def send_email(self, subject: str, body: str, to_addresses: List[str] = None):
        """Send email notification."""
        email_config = self.config.get("email", {})
        
        if not email_config.get("enabled", False):
            return {"status": "SKIPPED", "reason": "Email notifications disabled"}
        
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            to_addresses = to_addresses or email_config.get("to_addresses", [])
            if not to_addresses:
                return {"status": "ERROR", "error": "No recipient addresses"}
            
            msg = MIMEMultipart()
            msg['From'] = email_config.get("from_address", "")
            msg['To'] = ", ".join(to_addresses)
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'html'))
            
            server = smtplib.SMTP(email_config.get("smtp_server", "smtp.gmail.com"), 
                                 email_config.get("smtp_port", 587))
            server.starttls()
            server.login(email_config.get("username", ""), email_config.get("password", ""))
            server.send_message(msg)
            server.quit()
            
            self.log_notification("email", "SUCCESS", f"Sent to {len(to_addresses)} recipients")
            return {"status": "SUCCESS", "recipients": len(to_addresses)}
        
        except ImportError:
            error = "smtplib not available"
            self.log_notification("email", "ERROR", subject, error)
            return {"status": "ERROR", "error": error}
        except Exception as e:
            error = str(e)
            self.log_notification("email", "ERROR", subject, error)
            return {"status": "ERROR", "error": error}
    
    def send_webhook(self, url: str, payload: Dict[str, Any]):
        """Send webhook notification."""
        webhook_config = self.config.get("webhook", {})
        
        if not webhook_config.get("enabled", False):
            return {"status": "SKIPPED", "reason": "Webhook notifications disabled"}
        
        try:
            import requests
            
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            
            self.log_notification("webhook", "SUCCESS", f"Sent to {url}")
            return {"status": "SUCCESS", "url": url, "status_code": response.status_code}
        
        except ImportError:
            error = "requests library not installed"
            self.log_notification("webhook", "ERROR", url, error)
            return {"status": "ERROR", "error": error}
        except Exception as e:
            error = str(e)
            self.log_notification("webhook", "ERROR", url, error)
            return {"status": "ERROR", "error": error}
    
    def send_slack(self, message: str, channel: str = None):
        """Send Slack notification."""
        slack_config = self.config.get("slack", {})
        
        if not slack_config.get("enabled", False):
            return {"status": "SKIPPED", "reason": "Slack notifications disabled"}
        
        webhook_url = slack_config.get("webhook_url")
        if not webhook_url:
            return {"status": "ERROR", "error": "Slack webhook URL not configured"}
        
        payload = {
            "text": message,
            "channel": channel
        }
        
        return self.send_webhook(webhook_url, payload)
    
    def send_telegram(self, message: str):
        """Send Telegram notification."""
        telegram_config = self.config.get("telegram", {})
        
        if not telegram_config.get("enabled", False):
            return {"status": "SKIPPED", "reason": "Telegram notifications disabled"}
        
        bot_token = telegram_config.get("bot_token")
        chat_id = telegram_config.get("chat_id")
        
        if not bot_token or not chat_id:
            return {"status": "ERROR", "error": "Telegram bot token or chat ID not configured"}
        
        try:
            import requests
            
            url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
            payload = {
                "chat_id": chat_id,
                "text": message,
                "parse_mode": "HTML"
            }
            
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            
            self.log_notification("telegram", "SUCCESS", "Message sent")
            return {"status": "SUCCESS", "status_code": response.status_code}
        
        except ImportError:
            error = "requests library not installed"
            self.log_notification("telegram", "ERROR", message, error)
            return {"status": "ERROR", "error": error}
        except Exception as e:
            error = str(e)
            self.log_notification("telegram", "ERROR", message, error)
            return {"status": "ERROR", "error": error}
    
    def notify_alerts(self, alerts_data: Dict[str, Any]):
        """Send notification about alerts."""
        total_alerts = alerts_data.get("total_alerts", 0)
        critical = alerts_data.get("alerts_by_severity", {}).get("critical", 0)
        high = alerts_data.get("alerts_by_severity", {}).get("high", 0)
        
        if total_alerts == 0:
            return
        
        subject = f"ML Market Intelligence - {total_alerts} Alert(s) Detected"
        message = f"""
        <h2>ML Market Intelligence Alerts</h2>
        <p><strong>Total Alerts:</strong> {total_alerts}</p>
        <ul>
            <li><strong>Critical:</strong> {critical}</li>
            <li><strong>High:</strong> {high}</li>
        </ul>
        <p>Please review the alerts report for details.</p>
        """
        
        # Send via all enabled channels
        results = {}
        
        if self.config.get("email", {}).get("enabled", False):
            results["email"] = self.send_email(subject, message)
        
        if self.config.get("slack", {}).get("enabled", False):
            results["slack"] = self.send_slack(f"🚨 {subject}\n{message}")
        
        if self.config.get("telegram", {}).get("enabled", False):
            results["telegram"] = self.send_telegram(f"🚨 {subject}\n{message}")
        
        return results
    
    def notify_execution_complete(self, execution_results: Dict[str, Any]):
        """Send notification about execution completion."""
        success_count = sum(1 for r in execution_results.values() if r.get("status") == "SUCCESS")
        total_count = len(execution_results)
        
        subject = f"ML Market Intelligence - Execution Complete ({success_count}/{total_count})"
        message = f"""
        <h2>Pipeline Execution Complete</h2>
        <p><strong>Success Rate:</strong> {success_count}/{total_count} ({success_count/total_count*100:.1f}%)</p>
        <p>Execution completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        """
        
        results = {}
        
        if self.config.get("email", {}).get("enabled", False):
            results["email"] = self.send_email(subject, message)
        
        if self.config.get("slack", {}).get("enabled", False):
            results["slack"] = self.send_slack(f"✅ {subject}\n{message}")
        
        if self.config.get("telegram", {}).get("enabled", False):
            results["telegram"] = self.send_telegram(f"✅ {subject}\n{message}")
        
        return results


if __name__ == '__main__':
    notifier = NotificationSystem()
    
    # Example usage
    print("📧 Notification System initialized")
    print(f"📁 Config: {notifier.config_path}")
    print(f"📋 Logs: {notifier.log_file}")






































