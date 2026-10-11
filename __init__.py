"""
OpenWA - Lightweight Monolithic Python WhatsApp API Gateway with SQLite Persistence
"""

from .main import app, run
from .whatsapp import SessionManager
from .database import init_db

__version__ = "1.0.0"
__all__ = ["app", "run", "SessionManager", "init_db"]
