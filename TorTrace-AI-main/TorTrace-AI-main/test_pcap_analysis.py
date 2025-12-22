#!/usr/bin/env python3
"""Test synthetic Tor PCAP"""
from traffic_analysis.pcap_analyzer import TorTrafficAnalyzer

print('Testing PCAP Analysis with Synthetic Tor Traffic')
print('=' * 70)

analyzer = TorTrafficAnalyzer('data/tor_relays.db')
result = analyzer.analyze_pcap('data/pcap_files/synthetic_tor_test.pcap')

if result and result.get('tor_flows'):
    print(f'✓ SUCCESS! Tor flows detected!')
    print(f'  Tor flows: {len(result["tor_flows"])}')
    print(f'  Non-Tor packets: {result["non_tor_packets"]}')
    
    for flow_id, flow_data in list(result['tor_flows'].items())[:3]:
        print(f'\n  Flow: {flow_id}')
        print(f'    Relay: {flow_data["tor_relay"]["nickname"]}')
        print(f'    Packets: {len(flow_data["packet_timing"])}')
else:
    print('✗ No Tor flows detected')
