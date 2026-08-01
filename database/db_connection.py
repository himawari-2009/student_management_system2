"""
database/db_connection.py
Centralized MySQL connection handling (singleton-style).

Every DAO obtains its connection through get_connection() so there is a
single place that knows how to talk to MySQL. Connection settings come
from config.DB_CONFIG (server credentials), NOT application login
credentials.
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG
from utils.helper import get_logger

logger = get_logger(__name__)


class DBConnection:
    _connection = None

    @classmethod
    def get_connection(cls):
        """Return a live MySQL connection, (re)connecting if necessary."""
        try:
            if cls._connection is None or not cls._connection.is_connected():
                cls._connection = mysql.connector.connect(
                    host=DB_CONFIG["host"],
                    port=DB_CONFIG["port"],
                    user=DB_CONFIG["user"],
                    password=DB_CONFIG["password"],
                    database=DB_CONFIG["database"],
                )
                logger.info("Connected to MySQL database '%s'", DB_CONFIG["database"])
            return cls._connection
        except Error as e:
            logger.error("Database connection failed: %s", e)
            raise

    @classmethod
    def close_connection(cls):
        if cls._connection is not None and cls._connection.is_connected():
            cls._connection.close()
            cls._connection = None
            logger.info("MySQL connection closed")


def get_connection():
    """Convenience module-level function used throughout the DAO layer."""
    return DBConnection.get_connection()
