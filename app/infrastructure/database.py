"""
Database Infrastructure

MongoDB connection management and health checking.
"""

import os
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError


class Database:
    """
    MongoDB database connection manager.

    Implements the singleton pattern to ensure a single connection
    pool is shared across the application.
    """

    _instance = None
    _client = None
    _db = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def init_app(self, app):
        """
        Initialize database connection with Flask app context.

        Args:
            app: Flask application instance
        """
        mongo_uri = os.environ.get("MONGO_URI", "mongodb://localhost:27017/ecommerce")

        self._client = MongoClient(
            mongo_uri,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=5000
        )
        self._db = self._client.get_database()

        # Store reference in app config
        app.config["MONGO_CLIENT"] = self._client
        app.config["MONGO_DB"] = self._db

    @property
    def client(self):
        """Get the MongoDB client."""
        return self._client

    @property
    def db(self):
        """Get the database instance."""
        return self._db

    # Collection accessors
    @property
    def orders(self):
        """Get orders collection."""
        return self._db.orders

    @property
    def carts(self):
        """Get carts collection."""
        return self._db.carts

    @property
    def users(self):
        """Get users collection."""
        return self._db.users

    @property
    def password_reset_tokens(self):
        """Get password reset tokens collection."""
        return self._db.password_reset_tokens

    def health_check(self) -> dict:
        """
        Check database connection health.

        Returns:
            dict: Health status with connection details
        """
        try:
            # Ping the database
            self._client.admin.command("ping")

            # Get server info
            server_info = self._client.server_info()

            return {
                "status": "healthy",
                "connected": True,
                "version": server_info.get("version", "unknown"),
                "database": self._db.name
            }
        except ConnectionFailure as e:
            return {
                "status": "unhealthy",
                "connected": False,
                "error": f"Connection failed: {str(e)}"
            }
        except ServerSelectionTimeoutError as e:
            return {
                "status": "unhealthy",
                "connected": False,
                "error": f"Server selection timeout: {str(e)}"
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "connected": False,
                "error": str(e)
            }

    def close(self):
        """Close the database connection."""
        if self._client:
            self._client.close()


# Global database instance
db = Database()
