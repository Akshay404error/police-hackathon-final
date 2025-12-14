"""
Add custom IP address to KANDARI database for testing
"""

from pymongo import MongoClient
from datetime import datetime
import random

# Connect to MongoDB
client = MongoClient('mongodb://localhost:27017/')
db = client['kandari']
collection = db['tor_nodes']

print("="*80)
print("Adding Custom IP to KANDARI Database")
print("="*80)
print()

# Custom relay for Akshay D
custom_relay = {
    'fingerprint': 'AKSHAY' + ''.join(random.choices('0123456789ABCDEF', k=34)),
    'nickname': 'AkshayRelay',
    'address': '172.16.29.159',
    'or_port': 9001,
    'dir_port': 9030,
    'bandwidth': random.randint(5000000, 20000000),
    'uptime': random.randint(86400, 2592000),
    'flags': ['Exit', 'Fast', 'Running', 'Valid'],
    'country': 'IN',
    'country_name': 'India',
    'latitude': 12.9716,
    'longitude': 77.5946,
    'role': 'Exit',
    'exit_policy': 'accept *:*',
    'contact': 'Akshay D <akshay@kandari.local>',
    'platform': 'Tor 0.4.7.13 on Linux',
    'version': '0.4.7.13',
    'timestamp': datetime.now(),
    'last_seen': datetime.now(),
    'first_seen': datetime.now()
}

# Insert the relay
result = collection.update_one(
    {'address': '172.16.29.159'},
    {'$set': custom_relay},
    upsert=True
)

if result.upserted_id or result.modified_count > 0:
    print("[OK] Successfully added custom relay!")
    print()
    print(f"   Name: Akshay D")
    print(f"   IP Address: 172.16.29.159")
    print(f"   Nickname: AkshayRelay")
    print(f"   Country: India")
    print(f"   Role: Exit Node")
    print()
else:
    print("[ERROR] Failed to add relay")

# Verify
relay = collection.find_one({'address': '172.16.29.159'})
if relay:
    print("[OK] Verification successful!")
    print(f"   Relay found in database")
    print(f"   Fingerprint: {relay['fingerprint'][:16]}...")
    print()
else:
    print("[ERROR] Verification failed")

print("="*80)
print("Next Steps:")
print("="*80)
print()
print("1. Refresh the dashboard (F5 in browser)")
print("2. Go to 'Incident Investigation' view")
print("3. Enter IP: 172.16.29.159")
print("4. Click 'Run Trace Analysis'")
print("5. You should see analysis results for your IP!")
print()
print("="*80)

client.close()
