#!/usr/bin/env python3
"""
Forensic Report Download Demo
Shows how to download and use forensic reports
"""

import json
from pathlib import Path
from pcap_upload_handler import PCAPAnalysisHandler

print("=" * 70)
print("FORENSIC REPORT GENERATION DEMO")
print("=" * 70)

handler = PCAPAnalysisHandler()

# Get latest analysis
print("\n[STEP 1] Retrieving latest analysis...")
results = handler.list_results()

if not results:
    print("[ERROR] No analyses found. Run demo_pcap_system.py first")
    exit(1)

latest = results[0]
print(f"[OK] Found: {latest['pcap_file']}")

# Load the analysis JSON
analysis_file = Path("data/batch_results") / latest['filename']
with open(analysis_file) as f:
    analysis_data = json.load(f)

print(f"\n[STEP 2] Generating forensic report...")
print(f"         File: {analysis_data['filename']}")
print(f"         Packets: {analysis_data['total_packets']}")
print(f"         Confidence: {analysis_data['confidence_average']*100:.1f}%")

# Generate report
html_report = handler.generate_forensic_report(analysis_data)

print("[OK] Report generated successfully")

# Save report to file
report_filename = f"forensic_report_{analysis_data['filename'].split('.')[0]}.html"
with open(report_filename, 'w', encoding='utf-8') as f:
    f.write(html_report)

print(f"\n[STEP 3] Report saved")
print(f"         File: {report_filename}")
print(f"         Size: {len(html_report) / 1024:.1f} KB")

print("\n[STEP 4] How to download reports from web interface:")
print("         1. Open http://127.0.0.1:5001")
print("         2. View 'Analysis History' table")
print("         3. Click 'Download' button for any analysis")
print("         4. Report will download as HTML file")

print("\n[STEP 5] How to generate reports programmatically:")
print("""
from pcap_upload_handler import PCAPAnalysisHandler
import json

handler = PCAPAnalysisHandler()
results = handler.list_results()

# Load analysis
with open(f"data/batch_results/{results[0]['filename']}") as f:
    analysis = json.load(f)

# Generate report
report = handler.generate_forensic_report(analysis)

# Save or send
with open('my_report.html', 'w') as f:
    f.write(report)
""")

print("\n" + "=" * 70)
print("REPORT FEATURES:")
print("=" * 70)
print("✓ Professional formatting with gradient header")
print("✓ Verdict badge (Probable/Possible/None)")
print("✓ Traffic analysis metrics")
print("✓ Tor confidence scoring")
print("✓ Detected ports and indicators")
print("✓ Forensic conclusions")
print("✓ Recommendation for action")
print("✓ Complete metadata and timestamp")
print("\n" + "=" * 70)
print("✅ FORENSIC REPORTS READY FOR DOWNLOAD")
print("=" * 70)
