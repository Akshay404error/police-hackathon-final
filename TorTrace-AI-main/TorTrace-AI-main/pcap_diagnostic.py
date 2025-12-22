#!/usr/bin/env python3
"""
PCAP Analysis Diagnostic Script
Identifies issues with PCAP processing
"""

import sys
import os
from pathlib import Path

print("=" * 70)
print("PCAP ANALYSIS DIAGNOSTIC REPORT")
print("=" * 70)

# 1. Check database
print("\n1. DATABASE CHECK")
print("-" * 70)
db_path = "data/tor_relays.db"
if os.path.exists(db_path):
    print(f"✓ Database found: {db_path}")
    try:
        import sqlite3
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check for address column
        cursor.execute("PRAGMA table_info(relays)")
        columns = [row[1] for row in cursor.fetchall()]
        print(f"  Columns in 'relays' table: {', '.join(columns)}")
        
        if 'address' not in columns and 'ip' not in columns:
            print("  ⚠️  WARNING: No 'address' or 'ip' column found!")
            print("     Available columns:", columns)
        
        cursor.execute("SELECT COUNT(*) FROM relays")
        count = cursor.fetchone()[0]
        print(f"✓ Relays in database: {count}")
        
        conn.close()
    except Exception as e:
        print(f"✗ Error accessing database: {e}")
else:
    print(f"✗ Database NOT found: {db_path}")

# 2. Check PCAP files
print("\n2. PCAP FILES CHECK")
print("-" * 70)
pcap_dir = "data/pcap_files"
if os.path.exists(pcap_dir):
    pcap_files = list(Path(pcap_dir).glob("*.pcap"))
    print(f"✓ PCAP directory exists: {pcap_dir}")
    print(f"  Total PCAP files: {len(pcap_files)}")
    if pcap_files:
        print(f"  Sample files:")
        for f in pcap_files[:3]:
            size = f.stat().st_size
            print(f"    - {f.name} ({size:,} bytes)")
else:
    print(f"✗ PCAP directory NOT found: {pcap_dir}")

# 3. Check Scapy
print("\n3. SCAPY LIBRARY CHECK")
print("-" * 70)
try:
    import scapy
    from scapy.all import rdpcap, IP, TCP
    print(f"✓ Scapy installed: {scapy.__version__}")
    
    # Test reading a PCAP
    if pcap_files:
        test_pcap = pcap_files[0]
        print(f"  Testing with: {test_pcap.name}")
        try:
            packets = rdpcap(str(test_pcap))
            print(f"✓ PCAP read successfully: {len(packets)} packets")
            
            # Check for IP/TCP packets
            ip_packets = [p for p in packets if IP in p]
            tcp_packets = [p for p in packets if IP in p and TCP in p]
            print(f"  - IP packets: {len(ip_packets)}")
            print(f"  - TCP packets: {len(tcp_packets)}")
            
        except Exception as e:
            print(f"✗ Error reading PCAP: {e}")
except ImportError as e:
    print(f"✗ Scapy NOT installed: {e}")
    print("  Install with: pip install scapy")

# 4. Check pcap_analyzer module
print("\n4. PCAP ANALYZER MODULE CHECK")
print("-" * 70)
try:
    from traffic_analysis.pcap_analyzer import TorTrafficAnalyzer
    print("✓ TorTrafficAnalyzer imported successfully")
    
    # Try to initialize
    try:
        analyzer = TorTrafficAnalyzer('data/tor_relays.db')
        print(f"✓ Analyzer initialized")
        print(f"  Tor relays loaded: {len(analyzer.tor_relays)}")
        
        # Try to analyze
        if pcap_files:
            test_pcap = str(pcap_files[0])
            result = analyzer.analyze_pcap(test_pcap)
            if result:
                print(f"✓ PCAP analysis successful")
                print(f"  Tor flows found: {len(result['tor_flows'])}")
                print(f"  Non-Tor packets: {result['non_tor_packets']}")
            else:
                print(f"✗ PCAP analysis returned None")
    except Exception as e:
        print(f"✗ Error initializing analyzer: {e}")
        import traceback
        traceback.print_exc()
        
except ImportError as e:
    print(f"✗ Cannot import TorTrafficAnalyzer: {e}")

# 5. Summary
print("\n" + "=" * 70)
print("DIAGNOSTIC SUMMARY")
print("=" * 70)

print("""
POSSIBLE ISSUES & SOLUTIONS:

1. NO TOR RELAYS DETECTED:
   - Database schema mismatch (no 'address' column)
   - Solution: Update query to use available column names
   
2. NO TOR FLOWS IN PCAP:
   - Sample PCAP doesn't contain Tor traffic
   - Relays list may be outdated
   - Solution: Use real Tor traffic captures or verify relay IPs
   
3. SCAPY NOT FOUND:
   - Missing dependency
   - Solution: pip install scapy
   
4. EMPTY PCAP FILES:
   - Some files are very small (<100 bytes)
   - May not contain valid packet data
   - Solution: Use larger PCAP files (>1 KB)

NEXT STEPS:
- Run: python tests/feature_list.py data/pcap_files/sample.pcap
- Or:  python batch_analyzer.py
- Check data/batch_results/ for analysis output
""")

print("=" * 70)
