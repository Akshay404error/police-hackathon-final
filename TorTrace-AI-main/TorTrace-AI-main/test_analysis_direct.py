#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Direct PCAP Analysis Test (without Flask server)
"""

from pcap_upload_handler import PCAPAnalysisHandler
from pathlib import Path
import json
import sys

# Fix encoding for Windows
if sys.platform.startswith('win'):
    import os
    os.environ['PYTHONIOENCODING'] = 'utf-8'

print("=" * 70)
print("KANDARI PCAP Analysis Test")
print("=" * 70)

handler = PCAPAnalysisHandler()

# Find test PCAPs
pcap_dir = Path("data/pcap_files")
pcap_files = sorted(pcap_dir.glob("*.pcap"))[:5]

if not pcap_files:
    print("No PCAP files found!")
    exit(1)

print(f"\nFound {len(pcap_files)} PCAP files\n")

successful = 0
for pcap_file in pcap_files:
    print(f"Analyzing: {pcap_file.name}")
    
    result = handler.analyze_uploaded_pcap(str(pcap_file), pcap_file.name)
    
    if result['success']:
        print(f"  [OK] Success!")
        print(f"    - Packets: {result['total_packets']}")
        print(f"    - TCP Flows: {result['tcp_flows']}")
        print(f"    - Tor Indicators: {result['potential_tor_flows']}")
        print(f"    - Confidence: {result['confidence_average']*100:.1f}%")
        successful += 1
    else:
        print(f"  [FAIL] Error: {result.get('error', 'Unknown')}")
    print()

print("=" * 70)
print(f"[OK] Analysis Complete!")
print(f"     Successfully analyzed: {successful}/{len(pcap_files)} files")
print(f"     Results saved to: data/batch_results/")
print("=" * 70)

# Show analysis history
print("\nAnalysis History:")
print("-" * 70)
history = handler.list_results()
for item in history[:5]:
    print(f"  {item['pcap_file']:40} {item['packets']:8} packets")

if history:
    print(f"\n  Total analyses: {len(history)}")
