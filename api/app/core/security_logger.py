"""Security logger for payment and authentication events"""
import logging
from datetime import datetime
from typing import Dict, Any
import json
import os
from pathlib import Path


class SecurityLogger:
    """Specialized logger for security events"""

    def __init__(self, log_dir: str = "logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)

        # Payment security logger
        self.payment_logger = self._setup_logger(
            "payment_security", self.log_dir / "payment_security.log"
        )

        # Authentication security logger
        self.auth_logger = self._setup_logger(
            "auth_security", self.log_dir / "auth_security.log"
        )

        # General security logger
        self.security_logger = self._setup_logger(
            "security", self.log_dir / "security.log"
        )

    def _setup_logger(self, name: str, log_file: Path) -> logging.Logger:
        """Setup a logger with rotation and formatting"""
        logger = logging.getLogger(name)
        logger.setLevel(logging.INFO)

        # Prevent duplicate handlers
        if logger.handlers:
            return logger

        # File handler with rotation
        from logging.handlers import RotatingFileHandler

        handler = RotatingFileHandler(
            log_file, maxBytes=10 * 1024 * 1024, backupCount=10  # 10MB
        )

        # JSON formatter for structured logging
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
        handler.setFormatter(formatter)

        logger.addHandler(handler)
        return logger

    def log_payment_attempt(self, user_id: int, details: Dict[str, Any]) -> None:
        """Log payment attempts for fraud detection"""
        self.payment_logger.info(
            json.dumps(
                {
                    "event": "payment_attempt",
                    "user_id": user_id,
                    "timestamp": datetime.utcnow().isoformat(),
                    **details,
                }
            )
        )

    def log_payment_success(self, user_id: int, payment_id: int, amount: float) -> None:
        """Log successful payments"""
        self.payment_logger.info(
            json.dumps(
                {
                    "event": "payment_success",
                    "user_id": user_id,
                    "payment_id": payment_id,
                    "amount": amount,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            )
        )

    def log_payment_failure(
        self, user_id: int, reason: str, details: Dict[str, Any]
    ) -> None:
        """Log failed payments"""
        self.payment_logger.warning(
            json.dumps(
                {
                    "event": "payment_failure",
                    "user_id": user_id,
                    "reason": reason,
                    "timestamp": datetime.utcnow().isoformat(),
                    **details,
                }
            )
        )

    def log_suspicious_activity(
        self, user_id: int, activity_type: str, details: Dict[str, Any]
    ) -> None:
        """Log suspicious payment activity"""
        self.security_logger.warning(
            json.dumps(
                {
                    "event": "suspicious_activity",
                    "user_id": user_id,
                    "activity_type": activity_type,
                    "timestamp": datetime.utcnow().isoformat(),
                    **details,
                }
            )
        )

    def log_auth_attempt(
        self, email: str, success: bool, ip_address: str, user_agent: str
    ) -> None:
        """Log authentication attempts"""
        self.auth_logger.info(
            json.dumps(
                {
                    "event": "auth_attempt",
                    "email": email,
                    "success": success,
                    "ip_address": ip_address,
                    "user_agent": user_agent,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            )
        )

    def log_webhook_event(
        self,
        event_type: str,
        event_id: str,
        success: bool,
        details: Dict[str, Any] = None,
    ) -> None:
        """Log webhook events"""
        self.payment_logger.info(
            json.dumps(
                {
                    "event": "webhook",
                    "webhook_type": event_type,
                    "event_id": event_id,
                    "success": success,
                    "timestamp": datetime.utcnow().isoformat(),
                    **(details or {}),
                }
            )
        )

    def log_rate_limit_exceeded(
        self, user_id: int, endpoint: str, ip_address: str
    ) -> None:
        """Log rate limit violations"""
        self.security_logger.warning(
            json.dumps(
                {
                    "event": "rate_limit_exceeded",
                    "user_id": user_id,
                    "endpoint": endpoint,
                    "ip_address": ip_address,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            )
        )

    def get_recent_payment_attempts(self, user_id: int, hours: int = 1) -> int:
        """Get count of recent payment attempts for velocity checking"""
        # In production, this would query from a database or cache
        # For now, parse the log file (not efficient for production)
        count = 0
        cutoff_time = datetime.utcnow().timestamp() - (hours * 3600)

        try:
            log_file = self.log_dir / "payment_security.log"
            if log_file.exists():
                with open(log_file, "r") as f:
                    for line in f:
                        try:
                            if (
                                f'"user_id": {user_id}' in line
                                and '"event": "payment_attempt"' in line
                            ):
                                # Extract timestamp from log line
                                parts = line.split(" - ")
                                if parts:
                                    log_time = datetime.fromisoformat(
                                        parts[0]
                                    ).timestamp()
                                    if log_time > cutoff_time:
                                        count += 1
                        except Exception:
                            continue
        except Exception as e:
            logger = logging.getLogger(__name__)
            logger.error(f"Error reading payment logs: {str(e)}")

        return count


# Singleton instance
security_logger = SecurityLogger()
