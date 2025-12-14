"""
KANDARI - Populate Sample Data
WORKING VERSION - Adds 100 sample TOR relays to database
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from pymongo import MongoClient
from datetime import datetime
import random

# MongoDB connection
client = MongoClient('mongodb://localhost:27017/')
db = client['kandari']
collection = db['tor_nodes']

print("="*80)
print("KANDARI - Sample Data Population")
print("="*80)
print()

print("[1/2] Connecting to MongoDB...")
print(f"     Database: {db.name}")
print(f"     Collection: {collection.name}")
print()

print("[2/2] Creating 100 sample relays...")

countries = ['US', 'DE', 'FR', 'GB', 'NL', 'CA', 'SE', 'CH', 'AT', 'IT', 
             'ES', 'RU', 'JP', 'AU', 'BR', 'IN', 'CN', 'KR', 'MX', 'PL']
roles = ['Guard', 'Middle', 'Exit']

sample_relays = []

for i in range(100):
    is_exit = random.choice([True, False])
    is_guard = random.choice([True, False])
    
    relay = {
        'fingerprint': f"SAMPLE{i:04d}" + "A" * 36,
        'nickname': f"SampleRelay{i:03d}",
        'address': f"192.168.{i//256}.{i%256}",
        'or_port': 9001,
        'role': random.choice(roles),
        'is_exit': is_exit,
        'is_guard': is_guard,
        'is_running': True,
        'bandwidth': random.randint(100000, 10000000),
        'uptime': random.randint(3600, 2592000),
        'country': random.choice(countries),
        'flags': ['Fast', 'Stable', 'Running'],
        'timestamp': datetime.now(),
        'consensus_weight': random.randint(1, 10000),
        'exit_policy_summary': {'accept': ['*:80', '*:443'], 'reject': ['*:*']}
    }
    sample_relays.append(relay)

# Clear existing sample data
collection.delete_many({'fingerprint': {'$regex': '^SAMPLE'}})

# Insert new data
result = collection.insert_many(sample_relays)

print(f"     [OK] Inserted {len(result.inserted_ids)} relays")
print()

# Verify
count = collection.count_documents({})
print(f"Total relays in database: {count}")
print()

print("="*80)
print("[SUCCESS] Sample data populated!")
print("="*80)
print()
print("Next steps:")
print("  1. Refresh the dashboard (F5 in browser)")
print("  2. You will now see:")
print("     - Maps with country distribution")
print("     - Graphs and charts")
print("     - Network statistics")
print("     - ML anomaly scores")
print()
