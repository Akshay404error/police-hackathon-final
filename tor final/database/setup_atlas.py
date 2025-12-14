"""
KANDARI - MongoDB Atlas Setup Helper
Quick setup script for MongoDB Atlas cloud database
"""

import yaml
from pathlib import Path

def setup_mongodb_atlas():
    """Interactive setup for MongoDB Atlas."""
    
    print("=" * 80)
    print("KANDARI - MongoDB Atlas Setup")
    print("=" * 80)
    print()
    print("Follow these steps:")
    print()
    print("1. Go to: https://www.mongodb.com/cloud/atlas/register")
    print("2. Sign up for a free account")
    print("3. Create a free cluster (M0 tier)")
    print("4. Click 'Connect' → 'Connect your application'")
    print("5. Copy the connection string")
    print()
    print("Your connection string looks like:")
    print("mongodb+srv://username:password@cluster0.xxxxx.mongodb.net/")
    print()
    
    connection_string = input("Paste your MongoDB Atlas connection string here: ").strip()
    
    if not connection_string:
        print("\n❌ No connection string provided. Exiting.")
        return False
    
    # Update config file
    config_path = Path(__file__).parent.parent / "config" / "settings.yaml"
    
    try:
        # Load existing config
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f) or {}
        
        # Update MongoDB settings
        if 'mongodb' not in config:
            config['mongodb'] = {}
        
        # Add database name to connection string if not present
        if '?' in connection_string:
            # Has query params
            base, params = connection_string.split('?', 1)
            if not base.endswith('/kandari'):
                base = base.rstrip('/') + '/kandari'
            connection_string = f"{base}?{params}"
        else:
            # No query params
            connection_string = connection_string.rstrip('/') + '/kandari?retryWrites=true&w=majority'
        
        config['mongodb']['uri'] = connection_string
        config['mongodb']['database'] = 'kandari'
        
        # Save updated config
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(config, f, default_flow_style=False, sort_keys=False)
        
        print()
        print("✅ Configuration updated successfully!")
        print(f"✅ Config file: {config_path}")
        print()
        print("Next steps:")
        print("1. Run: python -m database.init_db")
        print("2. Run: python -m collector.tor_collector --once")
        print("3. View dashboard: http://localhost:8501")
        print()
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error updating config: {e}")
        print("\nManual setup:")
        print(f"Edit: {config_path}")
        print("Update the 'mongodb.uri' value with your connection string")
        return False


def test_connection():
    """Test MongoDB connection."""
    try:
        from database.connection import MongoDBConnection
        
        print("\nTesting MongoDB connection...")
        conn = MongoDBConnection()
        
        if conn.is_connected():
            print("✅ Successfully connected to MongoDB!")
            
            # Get database info
            db = conn.get_database()
            print(f"✅ Database: {db.name}")
            print(f"✅ Collections: {db.list_collection_names()}")
            
            return True
        else:
            print("❌ Could not connect to MongoDB")
            return False
            
    except Exception as e:
        print(f"❌ Connection error: {e}")
        return False


if __name__ == '__main__':
    import sys
    
    if '--test' in sys.argv:
        # Test existing connection
        test_connection()
    else:
        # Setup new connection
        if setup_mongodb_atlas():
            print("\nWould you like to test the connection now? (y/n): ", end='')
            response = input().strip().lower()
            
            if response == 'y':
                test_connection()
