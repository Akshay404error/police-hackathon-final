"""
KANDARI - Database Repositories
Data access layer for MongoDB collections
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import PyMongoError

from database.connection import MongoDBConnection

logger = logging.getLogger(__name__)


class RelayRepository:
    """
    Repository for relay data operations.
    
    Handles CRUD operations for TOR relay information in MongoDB.
    """
    
    def __init__(self, connection: Optional[MongoDBConnection] = None):
        """
        Initialize relay repository.
        
        Args:
            connection: MongoDB connection (optional, creates new if not provided)
        """
        self.connection = connection or MongoDBConnection()
        self.collection = self.connection.get_collection('relays')
        
        # Create indexes for efficient querying
        self._create_indexes()
        
        logger.info("Relay repository initialized")
    
    def _create_indexes(self):
        """Create database indexes for efficient querying."""
        try:
            # Index on fingerprint (unique identifier)
            self.collection.create_index([('fingerprint', ASCENDING)], unique=True)
            
            # Index on collection timestamp
            self.collection.create_index([('collected_at', DESCENDING)])
            
            # Index on country for geographic queries
            self.collection.create_index([('country', ASCENDING)])
            
            # Index on role for filtering
            self.collection.create_index([('role', ASCENDING)])
            
            # Compound index for common queries
            self.collection.create_index([
                ('is_running', ASCENDING),
                ('collected_at', DESCENDING)
            ])
            
            logger.info("Database indexes created successfully")
            
        except Exception as e:
            logger.warning(f"Error creating indexes: {e}")
    
    def insert(self, relay_data: Dict[str, Any]) -> Optional[str]:
        """
        Insert a single relay record.
        
        Args:
            relay_data: Relay information dictionary
            
        Returns:
            Inserted document ID or None if failed
        """
        try:
            result = self.collection.insert_one(relay_data)
            return str(result.inserted_id)
            
        except PyMongoError as e:
            logger.error(f"Error inserting relay: {e}")
            return None
    
    def bulk_insert(self, relays: List[Dict[str, Any]]) -> int:
        """
        Bulk insert relay records with upsert logic.
        
        Args:
            relays: List of relay information dictionaries
            
        Returns:
            Number of records inserted/updated
        """
        if not relays:
            return 0
        
        try:
            # Use bulk write with upsert for efficiency
            from pymongo import UpdateOne
            
            operations = []
            for relay in relays:
                fingerprint = relay.get('fingerprint')
                
                if not fingerprint:
                    continue
                
                # Upsert operation: update if exists, insert if not
                operations.append(
                    UpdateOne(
                        {'fingerprint': fingerprint},
                        {'$set': relay},
                        upsert=True
                    )
                )
            
            if operations:
                result = self.collection.bulk_write(operations, ordered=False)
                count = result.upserted_count + result.modified_count
                
                logger.info(f"Bulk insert: {result.upserted_count} inserted, "
                          f"{result.modified_count} updated")
                
                return count
            
            return 0
            
        except PyMongoError as e:
            logger.error(f"Error in bulk insert: {e}")
            return 0
    
    def find_by_fingerprint(self, fingerprint: str) -> Optional[Dict[str, Any]]:
        """
        Find relay by fingerprint.
        
        Args:
            fingerprint: Relay fingerprint
            
        Returns:
            Relay data or None if not found
        """
        try:
            return self.collection.find_one({'fingerprint': fingerprint})
        except PyMongoError as e:
            logger.error(f"Error finding relay: {e}")
            return None
    
    def find_all(
        self, 
        limit: int = 1000, 
        skip: int = 0,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Find all relays with optional filtering.
        
        Args:
            limit: Maximum number of records to return
            skip: Number of records to skip
            filters: MongoDB filter dictionary
            
        Returns:
            List of relay data
        """
        try:
            query = filters or {}
            cursor = self.collection.find(query).limit(limit).skip(skip).sort('collected_at', DESCENDING)
            return list(cursor)
            
        except PyMongoError as e:
            logger.error(f"Error finding relays: {e}")
            return []
    
    def find_by_role(self, role: str, limit: int = 1000) -> List[Dict[str, Any]]:
        """
        Find relays by role.
        
        Args:
            role: Relay role (Exit, Guard, Middle)
            limit: Maximum number of records
            
        Returns:
            List of relay data
        """
        return self.find_all(limit=limit, filters={'role': role})
    
    def find_by_country(self, country_code: str, limit: int = 1000) -> List[Dict[str, Any]]:
        """
        Find relays by country.
        
        Args:
            country_code: ISO country code
            limit: Maximum number of records
            
        Returns:
            List of relay data
        """
        return self.find_all(limit=limit, filters={'country': country_code})
    
    def find_active_relays(self, limit: int = 1000) -> List[Dict[str, Any]]:
        """
        Find currently active relays.
        
        Args:
            limit: Maximum number of records
            
        Returns:
            List of active relay data
        """
        return self.find_all(limit=limit, filters={'is_running': True})
    
    def count(self, filters: Optional[Dict[str, Any]] = None) -> int:
        """
        Count relays matching filters.
        
        Args:
            filters: MongoDB filter dictionary
            
        Returns:
            Count of matching relays
        """
        try:
            query = filters or {}
            return self.collection.count_documents(query)
        except PyMongoError as e:
            logger.error(f"Error counting relays: {e}")
            return 0
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get relay statistics.
        
        Returns:
            Dictionary of statistics
        """
        try:
            total = self.count()
            active = self.count({'is_running': True})
            exits = self.count({'role': 'Exit'})
            guards = self.count({'role': 'Guard'})
            
            return {
                'total_relays': total,
                'active_relays': active,
                'exit_nodes': exits,
                'guard_nodes': guards,
                'last_updated': datetime.now()
            }
            
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {}
    
    def delete_old_records(self, days: int = 30) -> int:
        """
        Delete records older than specified days.
        
        Args:
            days: Number of days to keep
            
        Returns:
            Number of deleted records
        """
        try:
            from datetime import timedelta
            
            cutoff_date = datetime.now() - timedelta(days=days)
            
            result = self.collection.delete_many({
                'collected_at': {'$lt': cutoff_date}
            })
            
            logger.info(f"Deleted {result.deleted_count} old records")
            return result.deleted_count
            
        except PyMongoError as e:
            logger.error(f"Error deleting old records: {e}")
            return 0


class AnomalyRepository:
    """Repository for anomaly detection results."""
    
    def __init__(self, connection: Optional[MongoDBConnection] = None):
        self.connection = connection or MongoDBConnection()
        self.collection = self.connection.get_collection('anomalies')
        logger.info("Anomaly repository initialized")
    
    def insert(self, anomaly_data: Dict[str, Any]) -> Optional[str]:
        """Insert anomaly record."""
        try:
            result = self.collection.insert_one(anomaly_data)
            return str(result.inserted_id)
        except PyMongoError as e:
            logger.error(f"Error inserting anomaly: {e}")
            return None


class AnalysisRepository:
    """Repository for analysis results."""
    
    def __init__(self, connection: Optional[MongoDBConnection] = None):
        self.connection = connection or MongoDBConnection()
        self.collection = self.connection.get_collection('analysis')
        logger.info("Analysis repository initialized")
    
    def insert(self, analysis_data: Dict[str, Any]) -> Optional[str]:
        """Insert analysis record."""
        try:
            result = self.collection.insert_one(analysis_data)
            return str(result.inserted_id)
        except PyMongoError as e:
            logger.error(f"Error inserting analysis: {e}")
            return None
