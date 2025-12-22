#!/usr/bin/env python3
"""
Quick PCAP Upload Test
"""
import requests
from pathlib import Path
import time

SERVER = "http://127.0.0.1:5001"
PCAP_DIR = Path("data/pcap_files")

print("=" * 70)
print("PCAP Upload Test - Quick Version")
print("=" * 70)

# Get test PCAP
pcap_files = sorted(list(PCAP_DIR.glob("*.pcap")))[:1]

if not pcap_files:
    print("[ERROR] No PCAP files found")
    exit(1)

pcap_file = pcap_files[0]
print(f"\n[TEST] Uploading: {pcap_file.name}")
print(f"       Size: {pcap_file.stat().st_size/1024:.1f} KB")

try:
    with open(pcap_file, 'rb') as f:
        files = {'file': (pcap_file.name, f, 'application/octet-stream')}
        print("\n[UPLOADING...]")
        response = requests.post(f"{SERVER}/upload_pcap", files=files, timeout=10)
    
    print(f"\n[RESPONSE] HTTP {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n[SUCCESS] Analysis Results:")
        print(f"  - Packets: {result.get('total_packets', 'N/A')}")
        print(f"  - TCP Flows: {result.get('tcp_flows', 'N/A')}")
        print(f"  - Tor Indicators: {result.get('potential_tor_flows', 'N/A')}")
        conf = result.get('confidence_average', 0)
        print(f"  - Confidence: {conf*100:.1f}%")
        print(f"\n[OK] UPLOAD AND ANALYSIS SUCCESSFUL!")
    else:
        print(f"[ERROR] {response.text}")

except requests.exceptions.Timeout:
    print("[TIMEOUT] Server took too long to respond")
except requests.exceptions.ConnectionError as e:
    print(f"[CONNECTION ERROR] {e}")
    print("[INFO] Make sure Flask server is running:")
    print("       python pcap_upload_app.py")
except Exception as e:
    print(f"[ERROR] {type(e).__name__}: {e}")

print("\n" + "=" * 70)
