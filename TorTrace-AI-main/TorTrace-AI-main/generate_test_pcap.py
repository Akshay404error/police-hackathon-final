#!/usr/bin/env python3
"""
Generate synthetic Tor traffic PCAP for testing
"""

from scapy.all import IP, TCP, wrpcap, RandShort
import time
import sqlite3

# Load real Tor relay IPs
conn = sqlite3.connect('data/tor_relays.db')
cursor = conn.cursor()
cursor.execute("SELECT address FROM relays LIMIT 10")
tor_ips = [row[0] for row in cursor.fetchall()]
conn.close()

print(f"Using {len(tor_ips)} Tor relay IPs: {tor_ips[:3]}...")

# Generate synthetic packets
packets = []
base_time = time.time()

for i in range(100):
    # Normal source IP
    src_ip = f"192.168.1.{i % 254 + 1}"
    # Tor relay destination
    dst_ip = tor_ips[i % len(tor_ips)]
    
    # Create TCP packet
    pkt = IP(src=src_ip, dst=dst_ip) / TCP(sport=RandShort(), dport=443, flags="S")
    pkt.time = base_time + (i * 0.01)  # 10ms apart
    packets.append(pkt)

# Write to PCAP
output_file = 'data/pcap_files/synthetic_tor_test.pcap'
wrpcap(output_file, packets)
print(f"✓ Synthetic Tor PCAP created: {output_file}")
print(f"  Packets: {len(packets)}")
print(f"  File size: {open(output_file, 'rb').read().__sizeof__()} bytes")
