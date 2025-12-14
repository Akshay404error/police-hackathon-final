"""
KANDARI - MongoDB Connection Manager
Handles MongoDB connection and database operations
"""

import logging
from typing import Optional
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

from utils.config import load_config

logger = logging.getLogger(__name__)


class MongoDBConnection:
    """
    MongoDB connection manager with connection pooling.
    
    Provides centralized database access and connection management.
    """
    
    _instance = None
    _client = None
    _database = None
    
    def __new__(cls):
        """Singleton pattern to ensure single connection instance."""
        if cls._instance is None:
            cls._instance = super(MongoDBConnection, cls).__new__(cls)
        return cls._instance
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize MongoDB connection.
        
        Args:
            config_path: Path to configuration file (optional)
        """
        if self._client is not None:
            return
        
        self.config = load_config(config_path)
        self._connect()
    
    def _connect(self):
        """Establish MongoDB connection."""
        try:
            mongo_config = self.config.get('mongodb', {})
            
            uri = mongo_config.get('uri', 'mongodb://localhost:27017')
            database_name = mongo_config.get('database', 'kandari')
            
            # Connection parameters
            max_pool_size = mongo_config.get('max_pool_size', 50)
            min_pool_size = mongo_config.get('min_pool_size', 10)
            
            # Create client with connection pooling
            self._client = MongoClient(
                uri,
                maxPoolSize=max_pool_size,
                minPoolSize=min_pool_size,
                serverSelectionTimeoutMS=5000
            )
            
            # Test connection
            self._client.admin.command('ping')
            
            # Get database
            self._database = self._client[database_name]
            
            logger.info(f"Connected to MongoDB: {database_name}")
            
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error connecting to MongoDB: {e}")
            raise
    
    def get_database(self):
        """
        Get database instance.
        
        Returns:
            MongoDB database instance
        """
        if self._database is None:
            self._connect()
        return self._database
    
    def get_collection(self, collection_name: str):
        """
        Get collection instance.
        
        Args:
            collection_name: Name of the collection
            
        Returns:
            MongoDB collection instance
        """
        db = self.get_database()
        
        # Get collection name from config if mapped
        collections_config = self.config.get('mongodb', {}).get('collections', {})
        actual_name = collections_config.get(collection_name, collection_name)
        
        return db[actual_name]
    
    def close(self):
        """Close MongoDB connection."""
        if self._client:
            self._client.close()
            self._client = None
            self._database = None
            logger.info("MongoDB connection closed")
    
    def is_connected(self) -> bool:
        """
        Check if connected to MongoDB.
        
        Returns:
            True if connected, False otherwise
        """
        if self._client is None:
            return False
        
        try:
            self._client.admin.command('ping')
            return True
        except Exception:
            return False
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
