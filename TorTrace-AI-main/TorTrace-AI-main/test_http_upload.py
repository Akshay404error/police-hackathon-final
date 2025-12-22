#!/usr/bin/env python3
"""
Test PCAP Upload and Analysis via HTTP
"""

import requests
import json
from pathlib import Path
import time
import socket

def wait_for_server(host, port, max_attempts=10):
    """Wait for server to be ready"""
    for attempt in range(max_attempts):
        try:
            sock = socket.create_connection((host, port), timeout=1)
            sock.close()
            return True
        except (socket.timeout, ConnectionRefusedError):
            if attempt < max_attempts - 1:
                time.sleep(0.5)
    return False

print("=" * 70)
print("KANDARI PCAP Upload Test via HTTP")
print("=" * 70)

SERVER = "http://127.0.0.1:5001"

# Wait for server
print("\n[INFO] Waiting for server to be ready...")
if not wait_for_server('127.0.0.1', 5001):
    print("[ERROR] Server not responding on port 5001")
    print("[INFO] Make sure Flask app is running:")
    print("      python pcap_upload_app.py")
    exit(1)

print("[OK] Server is ready!\n")

# Find test PCAPs
pcap_dir = Path("data/pcap_files")
pcap_files = list(pcap_dir.glob("*.pcap"))[:3]

if not pcap_files:
    print("[ERROR] No PCAP files found in data/pcap_files/")
    exit(1)

print(f"[OK] Found {len(pcap_files)} PCAP files\n")

# Upload each PCAP
successful = 0
for i, pcap_file in enumerate(pcap_files, 1):
    size_kb = pcap_file.stat().st_size / 1024
    print(f"[{i}/{len(pcap_files)}] Uploading: {pcap_file.name} ({size_kb:.1f} KB)")
    
    try:
        with open(pcap_file, 'rb') as f:
            files = {'file': (pcap_file.name, f, 'application/octet-stream')}
            response = requests.post(f"{SERVER}/upload_pcap", files=files, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print(f"        [OK] Analysis successful")
                print(f"            - Packets: {result.get('total_packets', 'N/A')}")
                print(f"            - TCP Flows: {result.get('tcp_flows', 'N/A')}")
                print(f"            - Tor Indicators: {result.get('potential_tor_flows', 'N/A')}")
                conf = result.get('confidence_average', 0)
                print(f"            - Confidence: {conf*100:.1f}%")
                successful += 1
            else:
                print(f"        [FAIL] {result.get('error', 'Unknown error')}")
        else:
            print(f"        [FAIL] HTTP {response.status_code}: {response.text}")
    
    except Exception as e:
        print(f"        [FAIL] {type(e).__name__}: {e}")
    
    print()

print("=" * 70)
print(f"[RESULT] Successfully uploaded: {successful}/{len(pcap_files)} files")
print("=" * 70)

# Show last few analyses
try:
    response = requests.get(f"{SERVER}/analysis_history")
    if response.status_code == 200:
        history = response.json()
        if history:
            print(f"\nAnalysis History (last 3):")
            for item in history[:3]:
                print(f"  - {item.get('pcap_file', 'Unknown'):40} {item.get('packets', 0):6} packets")
except Exception as e:
    print(f"\n[INFO] Could not fetch history: {e}")
