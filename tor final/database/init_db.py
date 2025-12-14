"""
KANDARI - MongoDB Database Initialization
Initialize MongoDB database with proper schema, indexes, and collections
"""

import logging
from datetime import datetime
from typing import Dict, Any, Optional
from pymongo import MongoClient, ASCENDING, DESCENDING, IndexModel
from pymongo.errors import CollectionInvalid, OperationFailure

from utils.config import load_config

logger = logging.getLogger(__name__)


class DatabaseInitializer:
    """
    Initialize MongoDB database with collections, indexes, and validators.
    
    Creates three main collections:
    - tor_nodes: Individual relay information
    - tor_snapshots: Time-stamped network snapshots
    - traffic_events: Traffic and anomaly events
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize database initializer.
        
        Args:
            config_path: Path to configuration file (optional)
        """
        self.config = load_config(config_path)
        mongo_config = self.config.get('mongodb', {})
        
        self.uri = mongo_config.get('uri', 'mongodb://localhost:27017')
        self.database_name = mongo_config.get('database', 'kandari')
        
        self.client = None
        self.db = None
        
        logger.info("Database initializer created")
    
    def connect(self):
        """Establish MongoDB connection."""
        try:
            self.client = MongoClient(self.uri, serverSelectionTimeoutMS=5000)
            self.client.admin.command('ping')
            self.db = self.client[self.database_name]
            
            logger.info(f"Connected to MongoDB database: {self.database_name}")
            
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise
    
    def initialize_all(self):
        """Initialize all collections with schemas and indexes."""
        if self.db is None:
            self.connect()
        
        logger.info("=" * 80)
        logger.info("Initializing MongoDB database...")
        logger.info("=" * 80)
        
        # Create collections
        self.create_tor_nodes_collection()
        self.create_tor_snapshots_collection()
        self.create_traffic_events_collection()
        
        # Create additional collections
        self.create_anomalies_collection()
        self.create_analysis_collection()
        self.create_reports_collection()
        
        logger.info("=" * 80)
        logger.info("Database initialization complete!")
        logger.info("=" * 80)
    
    def create_tor_nodes_collection(self):
        """
        Create tor_nodes collection with schema validation and indexes.
        
        Stores individual TOR relay information with deduplication.
        """
        collection_name = 'tor_nodes'
        
        try:
            # Create collection with validator
            validator = {
                '$jsonSchema': {
                    'bsonType': 'object',
                    'required': ['fingerprint', 'address', 'timestamp'],
                    'properties': {
                        'fingerprint': {
                            'bsonType': 'string',
                            'description': 'Unique relay fingerprint (required)'
                        },
                        'nickname': {
                            'bsonType': 'string',
                            'description': 'Relay nickname'
                        },
                        'address': {
                            'bsonType': 'string',
                            'description': 'IP address (required)'
                        },
                        'or_port': {
                            'bsonType': 'int',
                            'description': 'OR port number'
                        },
                        'dir_port': {
                            'bsonType': ['int', 'null'],
                            'description': 'Directory port number'
                        },
                        'role': {
                            'enum': ['Exit', 'Guard', 'Middle', 'Unknown'],
                            'description': 'Relay role'
                        },
                        'flags': {
                            'bsonType': 'array',
                            'items': {'bsonType': 'string'},
                            'description': 'Relay flags'
                        },
                        'bandwidth': {
                            'bsonType': ['int', 'null'],
                            'description': 'Bandwidth in bytes/sec'
                        },
                        'country': {
                            'bsonType': ['string', 'null'],
                            'description': 'Country code'
                        },
                        'timestamp': {
                            'bsonType': 'date',
                            'description': 'Collection timestamp (required)'
                        },
                        'last_seen': {
                            'bsonType': 'date',
                            'description': 'Last seen timestamp'
                        }
                    }
                }
            }
            
            try:
                self.db.create_collection(collection_name, validator=validator)
                logger.info(f"✅ Created collection: {collection_name}")
            except CollectionInvalid:
                logger.info(f"Collection {collection_name} already exists")
            
            # Create indexes
            collection = self.db[collection_name]
            
            indexes = [
                # Unique index on fingerprint to prevent duplicates
                IndexModel([('fingerprint', ASCENDING)], unique=True, name='idx_fingerprint'),
                
                # Index on timestamp for time-based queries
                IndexModel([('timestamp', DESCENDING)], name='idx_timestamp'),
                
                # Index on last_seen for active relay queries
                IndexModel([('last_seen', DESCENDING)], name='idx_last_seen'),
                
                # Compound index for role and timestamp
                IndexModel([('role', ASCENDING), ('timestamp', DESCENDING)], name='idx_role_timestamp'),
                
                # Index on country for geographic queries
                IndexModel([('country', ASCENDING)], name='idx_country'),
                
                # Index on address for IP lookups
                IndexModel([('address', ASCENDING)], name='idx_address'),
                
                # Compound index for active relays
                IndexModel([
                    ('flags', ASCENDING),
                    ('last_seen', DESCENDING)
                ], name='idx_flags_last_seen')
            ]
            
            collection.create_indexes(indexes)
            logger.info(f"✅ Created {len(indexes)} indexes for {collection_name}")
            
        except Exception as e:
            logger.error(f"Error creating {collection_name}: {e}")
            raise
    
    def create_tor_snapshots_collection(self):
        """
        Create tor_snapshots collection for time-stamped network snapshots.
        
        Stores complete network state at specific points in time.
        """
        collection_name = 'tor_snapshots'
        
        try:
            validator = {
                '$jsonSchema': {
                    'bsonType': 'object',
                    'required': ['snapshot_id', 'timestamp', 'total_relays'],
                    'properties': {
                        'snapshot_id': {
                            'bsonType': 'string',
                            'description': 'Unique snapshot identifier (required)'
                        },
                        'timestamp': {
                            'bsonType': 'date',
                            'description': 'Snapshot timestamp (required)'
                        },
                        'total_relays': {
                            'bsonType': 'int',
                            'minimum': 0,
                            'description': 'Total number of relays (required)'
                        },
                        'active_relays': {
                            'bsonType': 'int',
                            'minimum': 0,
                            'description': 'Number of active relays'
                        },
                        'exit_nodes': {
                            'bsonType': 'int',
                            'minimum': 0,
                            'description': 'Number of exit nodes'
                        },
                        'guard_nodes': {
                            'bsonType': 'int',
                            'minimum': 0,
                            'description': 'Number of guard nodes'
                        },
                        'total_bandwidth': {
                            'bsonType': ['long', 'null'],
                            'description': 'Total network bandwidth'
                        },
                        'relay_fingerprints': {
                            'bsonType': 'array',
                            'items': {'bsonType': 'string'},
                            'description': 'List of relay fingerprints in snapshot'
                        },
                        'statistics': {
                            'bsonType': 'object',
                            'description': 'Additional statistics'
                        }
                    }
                }
            }
            
            try:
                self.db.create_collection(collection_name, validator=validator)
                logger.info(f"✅ Created collection: {collection_name}")
            except CollectionInvalid:
                logger.info(f"Collection {collection_name} already exists")
            
            # Create indexes
            collection = self.db[collection_name]
            
            indexes = [
                # Unique index on snapshot_id
                IndexModel([('snapshot_id', ASCENDING)], unique=True, name='idx_snapshot_id'),
                
                # Index on timestamp for time-series queries
                IndexModel([('timestamp', DESCENDING)], name='idx_timestamp'),
                
                # Compound index for statistics queries
                IndexModel([
                    ('timestamp', DESCENDING),
                    ('total_relays', DESCENDING)
                ], name='idx_timestamp_total')
            ]
            
            collection.create_indexes(indexes)
            logger.info(f"✅ Created {len(indexes)} indexes for {collection_name}")
            
        except Exception as e:
            logger.error(f"Error creating {collection_name}: {e}")
            raise
    
    def create_traffic_events_collection(self):
        """
        Create traffic_events collection for traffic patterns and anomalies.
        
        Stores detected traffic events, patterns, and anomalies.
        """
        collection_name = 'traffic_events'
        
        try:
            validator = {
                '$jsonSchema': {
                    'bsonType': 'object',
                    'required': ['event_id', 'event_type', 'timestamp'],
                    'properties': {
                        'event_id': {
                            'bsonType': 'string',
                            'description': 'Unique event identifier (required)'
                        },
                        'event_type': {
                            'enum': ['anomaly', 'pattern', 'alert', 'incident'],
                            'description': 'Type of event (required)'
                        },
                        'timestamp': {
                            'bsonType': 'date',
                            'description': 'Event timestamp (required)'
                        },
                        'severity': {
                            'enum': ['low', 'medium', 'high', 'critical'],
                            'description': 'Event severity'
                        },
                        'relay_fingerprints': {
                            'bsonType': 'array',
                            'items': {'bsonType': 'string'},
                            'description': 'Related relay fingerprints'
                        },
                        'source_ips': {
                            'bsonType': 'array',
                            'items': {'bsonType': 'string'},
                            'description': 'Source IP addresses'
                        },
                        'destination_ips': {
                            'bsonType': 'array',
                            'items': {'bsonType': 'string'},
                            'description': 'Destination IP addresses'
                        },
                        'traffic_volume': {
                            'bsonType': ['long', 'null'],
                            'description': 'Traffic volume in bytes'
                        },
                        'description': {
                            'bsonType': 'string',
                            'description': 'Event description'
                        },
                        'metadata': {
                            'bsonType': 'object',
                            'description': 'Additional event metadata'
                        },
                        'resolved': {
                            'bsonType': 'bool',
                            'description': 'Whether event is resolved'
                        },
                        'resolved_at': {
                            'bsonType': ['date', 'null'],
                            'description': 'Resolution timestamp'
                        }
                    }
                }
            }
            
            try:
                self.db.create_collection(collection_name, validator=validator)
                logger.info(f"✅ Created collection: {collection_name}")
            except CollectionInvalid:
                logger.info(f"Collection {collection_name} already exists")
            
            # Create indexes
            collection = self.db[collection_name]
            
            indexes = [
                # Unique index on event_id
                IndexModel([('event_id', ASCENDING)], unique=True, name='idx_event_id'),
                
                # Index on timestamp for time-based queries
                IndexModel([('timestamp', DESCENDING)], name='idx_timestamp'),
                
                # Compound index for event type and severity
                IndexModel([
                    ('event_type', ASCENDING),
                    ('severity', ASCENDING),
                    ('timestamp', DESCENDING)
                ], name='idx_type_severity_timestamp'),
                
                # Index on resolved status
                IndexModel([('resolved', ASCENDING), ('timestamp', DESCENDING)], name='idx_resolved'),
                
                # Index on relay fingerprints for correlation
                IndexModel([('relay_fingerprints', ASCENDING)], name='idx_relay_fingerprints')
            ]
            
            collection.create_indexes(indexes)
            logger.info(f"✅ Created {len(indexes)} indexes for {collection_name}")
            
        except Exception as e:
            logger.error(f"Error creating {collection_name}: {e}")
            raise
    
    def create_anomalies_collection(self):
        """Create anomalies collection for ML-detected anomalies."""
        collection_name = 'anomalies'
        
        try:
            try:
                self.db.create_collection(collection_name)
                logger.info(f"✅ Created collection: {collection_name}")
            except CollectionInvalid:
                logger.info(f"Collection {collection_name} already exists")
            
            collection = self.db[collection_name]
            indexes = [
                IndexModel([('timestamp', DESCENDING)], name='idx_timestamp'),
                IndexModel([('relay_fingerprint', ASCENDING)], name='idx_relay'),
                IndexModel([('severity', ASCENDING)], name='idx_severity')
            ]
            collection.create_indexes(indexes)
            logger.info(f"✅ Created indexes for {collection_name}")
            
        except Exception as e:
            logger.error(f"Error creating {collection_name}: {e}")
    
    def create_analysis_collection(self):
        """Create analysis collection for correlation results."""
        collection_name = 'analysis'
        
        try:
            try:
                self.db.create_collection(collection_name)
                logger.info(f"✅ Created collection: {collection_name}")
            except CollectionInvalid:
                logger.info(f"Collection {collection_name} already exists")
            
            collection = self.db[collection_name]
            indexes = [
                IndexModel([('timestamp', DESCENDING)], name='idx_timestamp'),
                IndexModel([('analysis_type', ASCENDING)], name='idx_type')
            ]
            collection.create_indexes(indexes)
            logger.info(f"✅ Created indexes for {collection_name}")
            
        except Exception as e:
            logger.error(f"Error creating {collection_name}: {e}")
    
    def create_reports_collection(self):
        """Create reports collection for generated reports."""
        collection_name = 'reports'
        
        try:
            try:
                self.db.create_collection(collection_name)
                logger.info(f"✅ Created collection: {collection_name}")
            except CollectionInvalid:
                logger.info(f"Collection {collection_name} already exists")
            
            collection = self.db[collection_name]
            indexes = [
                IndexModel([('created_at', DESCENDING)], name='idx_created'),
                IndexModel([('report_type', ASCENDING)], name='idx_type')
            ]
            collection.create_indexes(indexes)
            logger.info(f"✅ Created indexes for {collection_name}")
            
        except Exception as e:
            logger.error(f"Error creating {collection_name}: {e}")
    
    def get_database_info(self) -> Dict[str, Any]:
        """
        Get database information and statistics.
        
        Returns:
            Dictionary with database info
        """
        if self.db is None:
            self.connect()
        
        info = {
            'database_name': self.database_name,
            'collections': self.db.list_collection_names(),
            'stats': {}
        }
        
        # Get stats for each collection
        for collection_name in info['collections']:
            try:
                stats = self.db.command('collStats', collection_name)
                info['stats'][collection_name] = {
                    'count': stats.get('count', 0),
                    'size': stats.get('size', 0),
                    'indexes': stats.get('nindexes', 0)
                }
            except Exception as e:
                logger.warning(f"Could not get stats for {collection_name}: {e}")
        
        return info
    
    def close(self):
        """Close MongoDB connection."""
        if self.client:
            self.client.close()
            logger.info("MongoDB connection closed")


def main():
    """Main entry point for database initialization."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Initialize KANDARI MongoDB Database')
    parser.add_argument('--config', type=str, help='Path to configuration file')
    parser.add_argument('--info', action='store_true', help='Show database info')
    
    args = parser.parse_args()
    
    initializer = DatabaseInitializer(config_path=args.config)
    
    if args.info:
        # Show database info
        info = initializer.get_database_info()
        print("\n" + "=" * 80)
        print(f"Database: {info['database_name']}")
        print("=" * 80)
        print(f"\nCollections: {len(info['collections'])}")
        for collection in info['collections']:
            stats = info['stats'].get(collection, {})
            print(f"  - {collection}: {stats.get('count', 0)} documents, {stats.get('indexes', 0)} indexes")
        print()
    else:
        # Initialize database
        initializer.initialize_all()
        
        # Show info
        info = initializer.get_database_info()
        print(f"\n[OK] Database initialized with {len(info['collections'])} collections")
    
    initializer.close()


if __name__ == '__main__':
    main()
