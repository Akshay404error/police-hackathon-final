"""
KANDARI - MongoDB Helper Functions
Insert and query helper functions for MongoDB collections
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from pymongo import DESCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError
import uuid

from database.connection import MongoDBConnection

logger = logging.getLogger(__name__)


class MongoDBHelpers:
    """
    Helper functions for MongoDB operations.
    
    Provides convenient methods for inserting and querying data
    across all collections.
    """
    
    def __init__(self, connection: Optional[MongoDBConnection] = None):
        """
        Initialize MongoDB helpers.
        
        Args:
            connection: MongoDB connection (optional)
        """
        self.connection = connection or MongoDBConnection()
        logger.info("MongoDB helpers initialized")
    
    # =========================================================================
    # TOR NODES - Insert Functions
    # =========================================================================
    
    def insert_tor_node(
        self,
        fingerprint: str,
        address: str,
        **kwargs
    ) -> Optional[str]:
        """
        Insert or update a TOR node (relay).
        
        Uses upsert to avoid duplicates based on fingerprint.
        
        Args:
            fingerprint: Unique relay fingerprint
            address: IP address
            **kwargs: Additional relay attributes
            
        Returns:
            Document ID or None if failed
        """
        try:
            collection = self.connection.get_collection('tor_nodes')
            
            # Prepare document
            document = {
                'fingerprint': fingerprint,
                'address': address,
                'timestamp': datetime.now(),
                'last_seen': datetime.now(),
                **kwargs
            }
            
            # Upsert: update if exists, insert if not
            result = collection.update_one(
                {'fingerprint': fingerprint},
                {
                    '$set': document,
                    '$setOnInsert': {'first_seen': datetime.now()}
                },
                upsert=True
            )
            
            if result.upserted_id:
                logger.debug(f"Inserted new node: {fingerprint}")
                return str(result.upserted_id)
            else:
                logger.debug(f"Updated existing node: {fingerprint}")
                return fingerprint
                
        except Exception as e:
            logger.error(f"Error inserting TOR node: {e}")
            return None
    
    def bulk_insert_tor_nodes(self, nodes: List[Dict[str, Any]]) -> int:
        """
        Bulk insert/update TOR nodes.
        
        Args:
            nodes: List of node dictionaries
            
        Returns:
            Number of nodes inserted/updated
        """
        if not nodes:
            return 0
        
        try:
            collection = self.connection.get_collection('tor_nodes')
            from pymongo import UpdateOne
            
            operations = []
            timestamp = datetime.now()
            
            for node in nodes:
                fingerprint = node.get('fingerprint')
                if not fingerprint:
                    continue
                
                # Add timestamps
                node['timestamp'] = timestamp
                node['last_seen'] = timestamp
                
                operations.append(
                    UpdateOne(
                        {'fingerprint': fingerprint},
                        {
                            '$set': node,
                            '$setOnInsert': {'first_seen': timestamp}
                        },
                        upsert=True
                    )
                )
            
            if operations:
                result = collection.bulk_write(operations, ordered=False)
                count = result.upserted_count + result.modified_count
                
                logger.info(f"Bulk insert nodes: {result.upserted_count} new, "
                          f"{result.modified_count} updated")
                
                return count
            
            return 0
            
        except Exception as e:
            logger.error(f"Error in bulk insert nodes: {e}")
            return 0
    
    # =========================================================================
    # TOR NODES - Query Functions
    # =========================================================================
    
    def get_tor_node(self, fingerprint: str) -> Optional[Dict[str, Any]]:
        """
        Get TOR node by fingerprint.
        
        Args:
            fingerprint: Relay fingerprint
            
        Returns:
            Node document or None
        """
        try:
            collection = self.connection.get_collection('tor_nodes')
            return collection.find_one({'fingerprint': fingerprint})
        except Exception as e:
            logger.error(f"Error getting node: {e}")
            return None
    
    def get_tor_nodes(
        self,
        filters: Optional[Dict[str, Any]] = None,
        limit: int = 1000,
        skip: int = 0,
        sort_by: str = 'last_seen'
    ) -> List[Dict[str, Any]]:
        """
        Get TOR nodes with filtering and pagination.
        
        Args:
            filters: MongoDB filter dictionary
            limit: Maximum results
            skip: Number to skip
            sort_by: Field to sort by
            
        Returns:
            List of node documents
        """
        try:
            collection = self.connection.get_collection('tor_nodes')
            query = filters or {}
            
            cursor = collection.find(query).limit(limit).skip(skip).sort(sort_by, DESCENDING)
            return list(cursor)
            
        except Exception as e:
            logger.error(f"Error getting nodes: {e}")
            return []
    
    def get_active_tor_nodes(self, minutes: int = 60) -> List[Dict[str, Any]]:
        """
        Get TOR nodes active within last N minutes.
        
        Args:
            minutes: Time window in minutes
            
        Returns:
            List of active node documents
        """
        cutoff = datetime.now() - timedelta(minutes=minutes)
        return self.get_tor_nodes(filters={'last_seen': {'$gte': cutoff}})
    
    def get_tor_nodes_by_role(self, role: str, limit: int = 1000) -> List[Dict[str, Any]]:
        """Get TOR nodes by role (Exit, Guard, Middle)."""
        return self.get_tor_nodes(filters={'role': role}, limit=limit)
    
    def get_tor_nodes_by_country(self, country: str, limit: int = 1000) -> List[Dict[str, Any]]:
        """Get TOR nodes by country code."""
        return self.get_tor_nodes(filters={'country': country}, limit=limit)
    
    def count_tor_nodes(self, filters: Optional[Dict[str, Any]] = None) -> int:
        """
        Count TOR nodes matching filters.
        
        Args:
            filters: MongoDB filter dictionary
            
        Returns:
            Count of matching nodes
        """
        try:
            collection = self.connection.get_collection('tor_nodes')
            return collection.count_documents(filters or {})
        except Exception as e:
            logger.error(f"Error counting nodes: {e}")
            return 0
    
    # =========================================================================
    # TOR SNAPSHOTS - Insert Functions
    # =========================================================================
    
    def insert_tor_snapshot(
        self,
        total_relays: int,
        relay_fingerprints: List[str],
        **kwargs
    ) -> Optional[str]:
        """
        Insert a TOR network snapshot.
        
        Args:
            total_relays: Total number of relays
            relay_fingerprints: List of relay fingerprints
            **kwargs: Additional snapshot attributes
            
        Returns:
            Snapshot ID or None if failed
        """
        try:
            collection = self.connection.get_collection('tor_snapshots')
            
            snapshot_id = f"snapshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
            
            document = {
                'snapshot_id': snapshot_id,
                'timestamp': datetime.now(),
                'total_relays': total_relays,
                'relay_fingerprints': relay_fingerprints,
                **kwargs
            }
            
            result = collection.insert_one(document)
            logger.info(f"Inserted snapshot: {snapshot_id} with {total_relays} relays")
            
            return snapshot_id
            
        except Exception as e:
            logger.error(f"Error inserting snapshot: {e}")
            return None
    
    # =========================================================================
    # TOR SNAPSHOTS - Query Functions
    # =========================================================================
    
    def get_tor_snapshot(self, snapshot_id: str) -> Optional[Dict[str, Any]]:
        """Get TOR snapshot by ID."""
        try:
            collection = self.connection.get_collection('tor_snapshots')
            return collection.find_one({'snapshot_id': snapshot_id})
        except Exception as e:
            logger.error(f"Error getting snapshot: {e}")
            return None
    
    def get_tor_snapshots(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get TOR snapshots within time range.
        
        Args:
            start_time: Start of time range
            end_time: End of time range
            limit: Maximum results
            
        Returns:
            List of snapshot documents
        """
        try:
            collection = self.connection.get_collection('tor_snapshots')
            
            query = {}
            if start_time or end_time:
                query['timestamp'] = {}
                if start_time:
                    query['timestamp']['$gte'] = start_time
                if end_time:
                    query['timestamp']['$lte'] = end_time
            
            cursor = collection.find(query).limit(limit).sort('timestamp', DESCENDING)
            return list(cursor)
            
        except Exception as e:
            logger.error(f"Error getting snapshots: {e}")
            return []
    
    def get_latest_snapshot(self) -> Optional[Dict[str, Any]]:
        """Get the most recent TOR snapshot."""
        snapshots = self.get_tor_snapshots(limit=1)
        return snapshots[0] if snapshots else None
    
    # =========================================================================
    # TRAFFIC EVENTS - Insert Functions
    # =========================================================================
    
    def insert_traffic_event(
        self,
        event_type: str,
        **kwargs
    ) -> Optional[str]:
        """
        Insert a traffic event.
        
        Args:
            event_type: Type of event (anomaly, pattern, alert, incident)
            **kwargs: Additional event attributes
            
        Returns:
            Event ID or None if failed
        """
        try:
            collection = self.connection.get_collection('traffic_events')
            
            event_id = f"event_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
            
            document = {
                'event_id': event_id,
                'event_type': event_type,
                'timestamp': datetime.now(),
                'resolved': False,
                **kwargs
            }
            
            result = collection.insert_one(document)
            logger.info(f"Inserted event: {event_id} ({event_type})")
            
            return event_id
            
        except Exception as e:
            logger.error(f"Error inserting event: {e}")
            return None
    
    # =========================================================================
    # TRAFFIC EVENTS - Query Functions
    # =========================================================================
    
    def get_traffic_event(self, event_id: str) -> Optional[Dict[str, Any]]:
        """Get traffic event by ID."""
        try:
            collection = self.connection.get_collection('traffic_events')
            return collection.find_one({'event_id': event_id})
        except Exception as e:
            logger.error(f"Error getting event: {e}")
            return None
    
    def get_traffic_events(
        self,
        event_type: Optional[str] = None,
        severity: Optional[str] = None,
        resolved: Optional[bool] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get traffic events with filtering.
        
        Args:
            event_type: Filter by event type
            severity: Filter by severity
            resolved: Filter by resolved status
            start_time: Start of time range
            end_time: End of time range
            limit: Maximum results
            
        Returns:
            List of event documents
        """
        try:
            collection = self.connection.get_collection('traffic_events')
            
            query = {}
            
            if event_type:
                query['event_type'] = event_type
            
            if severity:
                query['severity'] = severity
            
            if resolved is not None:
                query['resolved'] = resolved
            
            if start_time or end_time:
                query['timestamp'] = {}
                if start_time:
                    query['timestamp']['$gte'] = start_time
                if end_time:
                    query['timestamp']['$lte'] = end_time
            
            cursor = collection.find(query).limit(limit).sort('timestamp', DESCENDING)
            return list(cursor)
            
        except Exception as e:
            logger.error(f"Error getting events: {e}")
            return []
    
    def get_unresolved_events(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get unresolved traffic events."""
        return self.get_traffic_events(resolved=False, limit=limit)
    
    def resolve_event(self, event_id: str) -> bool:
        """
        Mark an event as resolved.
        
        Args:
            event_id: Event ID
            
        Returns:
            True if successful, False otherwise
        """
        try:
            collection = self.connection.get_collection('traffic_events')
            
            result = collection.update_one(
                {'event_id': event_id},
                {
                    '$set': {
                        'resolved': True,
                        'resolved_at': datetime.now()
                    }
                }
            )
            
            return result.modified_count > 0
            
        except Exception as e:
            logger.error(f"Error resolving event: {e}")
            return False
    
    # =========================================================================
    # Statistics and Aggregation
    # =========================================================================
    
    def get_network_statistics(self) -> Dict[str, Any]:
        """
        Get overall network statistics.
        
        Returns:
            Dictionary of statistics
        """
        try:
            stats = {
                'total_nodes': self.count_tor_nodes(),
                'active_nodes': self.count_tor_nodes({'last_seen': {'$gte': datetime.now() - timedelta(hours=1)}}),
                'exit_nodes': self.count_tor_nodes({'role': 'Exit'}),
                'guard_nodes': self.count_tor_nodes({'role': 'Guard'}),
                'middle_nodes': self.count_tor_nodes({'role': 'Middle'}),
                'total_snapshots': self.connection.get_collection('tor_snapshots').count_documents({}),
                'total_events': self.connection.get_collection('traffic_events').count_documents({}),
                'unresolved_events': self.connection.get_collection('traffic_events').count_documents({'resolved': False}),
                'timestamp': datetime.now()
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {}
    
    def get_country_distribution(self) -> List[Dict[str, Any]]:
        """
        Get distribution of nodes by country.
        
        Returns:
            List of {country, count} dictionaries
        """
        try:
            collection = self.connection.get_collection('tor_nodes')
            
            pipeline = [
                {'$group': {
                    '_id': '$country',
                    'count': {'$sum': 1}
                }},
                {'$sort': {'count': -1}},
                {'$limit': 50}
            ]
            
            results = list(collection.aggregate(pipeline))
            
            return [
                {'country': r['_id'], 'count': r['count']}
                for r in results
                if r['_id']  # Filter out null countries
            ]
            
        except Exception as e:
            logger.error(f"Error getting country distribution: {e}")
            return []
