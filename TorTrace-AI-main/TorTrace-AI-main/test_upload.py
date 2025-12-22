#!/usr/bin/env python3
"""
Test PCAP Upload and Analysis
"""

import requests
import json
from pathlib import Path

print("=" * 70)
print("KANDARI PCAP Upload Test")
print("=" * 70)

SERVER = "http://127.0.0.1:5001"

# Find a test PCAP
pcap_dir = Path("data/pcap_files")
pcap_files = list(pcap_dir.glob("*.pcap"))[:3]

if not pcap_files:
    print("No PCAP files found!")
    exit(1)

print(f"\n✓ Found {len(pcap_files)} PCAP files")

for pcap_file in pcap_files:
    print(f"\n📤 Uploading: {pcap_file.name} ({pcap_file.stat().st_size:,} bytes)")
    
    with open(pcap_file, 'rb') as f:
        files = {'file': (pcap_file.name, f)}
        response = requests.post(f"{SERVER}/upload_pcap", files=files)
    
    if response.status_code == 200:
        result = response.json()
        if result['success']:
            print(f"  ✓ Success!")
            print(f"    - Packets: {result['total_packets']}")
            print(f"    - TCP Flows: {result['tcp_flows']}")
            print(f"    - Tor Indicators: {result['potential_tor_flows']}")
            print(f"    - Confidence: {result['confidence_average']*100:.1f}%")
        else:
            print(f"  ✗ Error: {result.get('error', 'Unknown')}")
    else:
        print(f"  ✗ Upload failed: {response.status_code}")

print("\n" + "=" * 70)
print("✅ Test Complete!")
print(f"Access Dashboard: {SERVER}/")
print("=" * 70)
