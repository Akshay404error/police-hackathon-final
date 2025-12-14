# KANDARI - TOR Network Monitor & Trace System

## Overview

KANDARI is a professional-grade TOR network monitoring and trace analysis system designed for law enforcement investigations. It provides real-time network monitoring, ML-powered anomaly detection, incident investigation capabilities, and comprehensive forensic reporting.

## Key Features

### 🔐 Authentication & Security
- Face verification login system
- Secure password hashing (SHA-256)
- Activity logging for all user actions
- Session management

### 🌍 Network Monitoring
- Real-time TOR network overview
- Global relay distribution maps
- Country-based analytics
- 100+ sample relays for demo

### 🤖 ML-Powered Anomaly Detection
- Heuristic-based anomaly scoring
- Bandwidth, uptime, and flag analysis
- Real-time threat detection
- Severity classification (high/medium/low)

### 🔍 Incident Investigation
- IP-based trace analysis
- Path correlation engine
- Confidence scoring
- Multi-factor analysis

### 📊 Network Analytics
- Bandwidth distribution charts
- Uptime analysis
- Node statistics
- Detailed relay information

### 📄 Forensic Reporting
- PDF, CSV, TXT, MD, JSON, DOCX formats
- Comprehensive incident reports
- Evidence documentation
- Chain of custody support

## Quick Start

### Prerequisites
- Python 3.10+
- MongoDB (optional for demo)
- 4GB RAM minimum
- Windows 10/11

### Installation & Launch

**First Time Setup:**
```bash
python start_api.py
```

**In another terminal:**
```bash
streamlit run main.py
```

**Access:**
- Dashboard: http://localhost:8501
- API Docs: http://localhost:8000/docs

### First Use

1. **Create Account**
   - Navigate to Sign Up tab
   - Fill in credentials
   - Complete face verification
   - Create account

2. **Login**
   - Enter username/password
   - Complete face verification
   - Access dashboard

3. **Explore Features**
   - Overview: Network statistics and maps
   - Investigation: Analyze incidents (use IP: 192.168.0.0)
   - Anomaly Detection: ML-powered threat detection
   - Analytics: Detailed network analysis

## System Architecture

### Components

**Frontend:**
- Streamlit dashboard with black theme
- Real-time data visualization
- Interactive maps and charts

**Backend:**
- FastAPI REST API (9 endpoints)
- MongoDB database
- ML anomaly detection
- Correlation engine

**Authentication:**
- Face verification (OpenCV)
- Password hashing
- Activity logging

**Data:**
- 100 sample TOR relays
- Real-time data collection support
- MongoDB storage

## Use Cases

### Law Enforcement Investigations
- Track TOR network activity
- Correlate incident data
- Generate forensic reports
- Analyze traffic patterns

### Network Security Research
- Monitor TOR network health
- Detect anomalies
- Study relay behavior
- Network topology analysis

### Hackathon Demo
- Complete working system
- Sample data included
- Professional UI
- Real-time capabilities

## Technical Highlights

- **Black Background Theme**: Professional dark UI
- **Real-time Updates**: Auto-refresh every 30 seconds
- **ML Integration**: Anomaly detection without complex training
- **Scalable**: MongoDB backend for large datasets
- **Ethical**: Metadata-only, no deanonymization

## Data Privacy

**What We Collect:**
- TOR relay metadata (IP, bandwidth, uptime, flags)
- Network statistics
- User activity logs (for system users)

**What We DON'T Collect:**
- TOR user traffic
- Payload data
- Personal information
- Browsing history

## System Status

✅ **Production Ready**
- All features implemented
- Tested and stable
- Demo-ready
- Comprehensive documentation

## Support

For issues or questions:
1. Check API documentation: http://localhost:8000/docs
2. Review activity logs: `data/activity_logs/user_activity.json`
3. Check system logs: `logs/`

## License

Professional investigation tool for law enforcement use.

## Disclaimer

KANDARI is designed for legitimate law enforcement investigations only. It does NOT deanonymize TOR users and operates on metadata only. Use responsibly and in accordance with applicable laws.

---

**Version:** 2.0  
**Status:** Production Ready  
**Last Updated:** December 2025
