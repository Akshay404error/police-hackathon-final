# KANDARI - System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│                     (Streamlit Dashboard)                       │
│  ┌──────────┬──────────────┬─────────────┬──────────────────┐  │
│  │ Overview │ Investigation│  Anomaly    │    Analytics     │  │
│  │          │              │  Detection  │                  │  │
│  └──────────┴──────────────┴─────────────┴──────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTP/REST
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                        API LAYER (FastAPI)                      │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  /nodes  /stats  /trace  /ml/scores  /reports  /health  │  │
│  └──────────────────────────────────────────────────────────┘  │
└───┬─────────────┬─────────────┬─────────────┬──────────────────┘
    │             │             │             │
    ▼             ▼             ▼             ▼
┌─────────┐ ┌──────────┐ ┌───────────┐ ┌─────────────┐
│Database │ │Correlation│ │ML Models  │ │TOR Collector│
│ Helpers │ │  Engine   │ │           │ │             │
└────┬────┘ └─────┬─────┘ └─────┬─────┘ └──────┬──────┘
     │            │             │              │
     ▼            ▼             ▼              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      DATA LAYER (MongoDB)                       │
│  ┌──────────┬──────────────┬──────────────┬─────────────────┐  │
│  │tor_nodes │tor_snapshots │traffic_events│   ml_scores     │  │
│  └──────────┴──────────────┴──────────────┴─────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## Component Architecture

### 1. Frontend Layer (Streamlit)

```
dashboard/
├── app.py (Main Dashboard)
│   ├── Authentication Check
│   ├── View Routing
│   └── Real-time Updates
│
└── Views:
    ├── Overview
    │   ├── Network Statistics
    │   ├── Global Map
    │   └── Country Distribution
    │
    ├── Investigation
    │   ├── Incident Input
    │   ├── Trace Analysis
    │   └── Path Correlation
    │
    ├── Anomaly Detection
    │   ├── ML Scores
    │   ├── Anomaly Distribution
    │   └── Top Anomalies
    │
    └── Analytics
        ├── Bandwidth Charts
        ├── Uptime Analysis
        └── Node Details
```

### 2. Authentication Layer

```
auth/
├── auth_system.py
│   ├── login_page()
│   │   ├── Username/Password
│   │   └── Face Verification
│   │
│   ├── signup_page()
│   │   ├── User Registration
│   │   └── Photo Capture
│   │
│   ├── check_authentication()
│   └── log_activity()
│
└── Data Storage:
    ├── data/users/users.json
    ├── data/photos/*.png
    └── data/activity_logs/user_activity.json
```

### 3. API Layer (FastAPI)

```
api/
├── main.py (FastAPI App)
│   ├── CORS Middleware
│   ├── Error Handling
│   └── Endpoints:
│       ├── GET  /health
│       ├── GET  /nodes
│       ├── GET  /stats
│       ├── POST /trace
│       ├── POST /ml/scores
│       ├── POST /ml/train
│       ├── POST /reports/generate
│       ├── GET  /snapshots
│       └── GET  /events
│
└── models.py (Pydantic Models)
    ├── Request Models
    └── Response Models
```

### 4. Database Layer

```
database/
├── connection.py
│   └── MongoDBConnection
│       ├── connect()
│       ├── get_collection()
│       └── close()
│
├── helpers.py
│   └── MongoDBHelpers
│       ├── insert_tor_node()
│       ├── get_tor_nodes()
│       ├── get_network_statistics()
│       └── get_country_distribution()
│
└── Collections:
    ├── tor_nodes
    │   ├── fingerprint (indexed)
    │   ├── address
    │   ├── bandwidth
    │   ├── uptime
    │   ├── flags
    │   └── country
    │
    ├── tor_snapshots
    │   ├── snapshot_id
    │   ├── timestamp
    │   └── relay_fingerprints
    │
    ├── traffic_events
    │   ├── event_id
    │   ├── event_type
    │   ├── severity
    │   └── timestamp
    │
    └── ml_scores
        ├── fingerprint
        ├── anomaly_score
        ├── is_anomaly
        └── severity
```

### 5. ML Layer

```
ml_models/
├── autoencoder.py
│   └── TORAutoencoder
│       ├── build_model()
│       ├── train()
│       ├── detect_anomalies()
│       └── save/load()
│
├── lstm_model.py
│   └── TORLSTM
│       ├── build_model()
│       ├── train()
│       ├── predict()
│       └── save/load()
│
└── trainer.py
    └── MLTrainer
        ├── prepare_data()
        ├── train_autoencoder()
        ├── train_lstm()
        └── evaluate()
```

### 6. Feature Engineering Layer

```
features/
├── relay_features.py
│   └── RelayFeatureExtractor
│       ├── extract_uptime_features()
│       ├── extract_bandwidth_features()
│       ├── extract_role_features()
│       └── extract_geographic_features()
│
├── temporal_features.py
│   └── TemporalFeatureExtractor
│       ├── extract_rolling_stats()
│       ├── extract_trends()
│       └── extract_variance_metrics()
│
├── network_features.py
│   └── NetworkFeatureExtractor
│       ├── extract_topology_features()
│       ├── extract_distribution_features()
│       └── extract_health_indicators()
│
└── pipeline.py
    └── FeaturePipeline
        ├── extract_all_features()
        ├── create_ml_ready_features()
        └── scale_features()
```

### 7. Correlation Engine

```
correlation/
├── path_correlator.py
│   └── TORPathCorrelator
│       ├── build_network_graph()
│       ├── find_probable_paths()
│       ├── calculate_confidence()
│       └── rank_paths()
│
└── trace_analyzer.py
    └── TORTraceAnalyzer
        ├── analyze_incident()
        ├── correlate_timing()
        ├── generate_report()
        └── batch_analyze()
```

### 8. Reporting Layer

```
reports/
└── forensic_report.py
    └── ForensicReportGenerator
        ├── generate_pdf()
        ├── generate_csv()
        ├── generate_txt()
        ├── generate_markdown()
        ├── generate_json()
        └── generate_docx()
```

### 9. TOR Collection Layer

```
collector/
├── tor_collector.py
│   └── TORCollector
│       ├── connect_to_tor()
│       ├── fetch_consensus()
│       ├── fetch_descriptors()
│       └── store_relay_data()
│
└── proxy_manager.py
    └── ProxyManager
        ├── configure_proxy()
        ├── rotate_proxy()
        └── check_health()
```

## Data Flow Architecture

### 1. User Authentication Flow

```
User → Login Page → Face Verification → Password Check
                         ↓
                    Activity Log
                         ↓
                   Session Created
                         ↓
                   Dashboard Access
```

### 2. Network Monitoring Flow

```
TOR Network → Collector → MongoDB → API → Dashboard
                             ↓
                      Feature Extraction
                             ↓
                         ML Models
                             ↓
                      Anomaly Scores
```

### 3. Investigation Flow

```
User Input (IP/Fingerprint) → API → Trace Analyzer
                                        ↓
                                  Correlation Engine
                                        ↓
                                  Confidence Scoring
                                        ↓
                                   Path Ranking
                                        ↓
                                 Results Display
```

### 4. ML Anomaly Detection Flow

```
TOR Relay Data → Feature Engineering → ML Models
                                          ↓
                                   Anomaly Scores
                                          ↓
                                   Severity Classification
                                          ↓
                                   Dashboard Display
```

## Security Architecture

### Authentication Flow

```
┌──────────────┐
│   User       │
└──────┬───────┘
       │ 1. Username/Password
       ▼
┌──────────────────┐
│  Password Hash   │
│  Verification    │
└──────┬───────────┘
       │ 2. Face Capture
       ▼
┌──────────────────┐
│ Face Detection   │
│ (OpenCV)         │
└──────┬───────────┘
       │ 3. Verification Success
       ▼
┌──────────────────┐
│ Session Created  │
│ Activity Logged  │
└──────────────────┘
```

### Data Security

- **Password Hashing**: SHA-256
- **Face Photos**: Stored locally in `data/photos/`
- **Activity Logs**: JSON format in `data/activity_logs/`
- **Session Management**: Streamlit session state

## Deployment Architecture

### Local Deployment

```
┌─────────────────────────────────────┐
│         Windows Machine             │
│                                     │
│  ┌──────────────┐  ┌─────────────┐ │
│  │ API Server   │  │ Dashboard   │ │
│  │ Port 8000    │  │ Port 8501   │ │
│  └──────┬───────┘  └──────┬──────┘ │
│         │                 │        │
│         └────────┬────────┘        │
│                  │                 │
│         ┌────────▼────────┐        │
│         │    MongoDB      │        │
│         │  localhost:27017│        │
│         └─────────────────┘        │
└─────────────────────────────────────┘
```

### Process Management

```
START_KANDARI.bat
    ├── Start API Server (python start_api.py)
    │   └── Uvicorn on port 8000
    │
    └── Start Dashboard (streamlit run main.py)
        └── Streamlit on port 8501
```

## Scalability Architecture

### Horizontal Scaling (Future)

```
┌──────────────┐
│ Load Balancer│
└──────┬───────┘
       │
       ├─────────┬─────────┬─────────┐
       ▼         ▼         ▼         ▼
   ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐
   │API-1 │  │API-2 │  │API-3 │  │API-N │
   └───┬──┘  └───┬──┘  └───┬──┘  └───┬──┘
       │         │         │         │
       └─────────┴────┬────┴─────────┘
                      ▼
              ┌───────────────┐
              │ MongoDB Cluster│
              └───────────────┘
```

## Technology Stack Diagram

```
┌─────────────────────────────────────────────────┐
│              PRESENTATION LAYER                 │
│  Streamlit │ Plotly │ Matplotlib │ Custom CSS  │
└─────────────────────┬───────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────┐
│              APPLICATION LAYER                  │
│  FastAPI │ Pydantic │ Uvicorn │ CORS           │
└─────────────────────┬───────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────┐
│              BUSINESS LOGIC LAYER               │
│  Correlation │ ML Models │ Features │ Reports  │
└─────────────────────┬───────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────┐
│              DATA ACCESS LAYER                  │
│  PyMongo │ Database Helpers │ Queries          │
└─────────────────────┬───────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────┐
│              DATA STORAGE LAYER                 │
│  MongoDB │ JSON Files │ File System            │
└─────────────────────────────────────────────────┘
```

## Module Dependencies

```
main.py
  ├── auth/auth_system.py
  │   ├── opencv-python
  │   ├── pillow
  │   └── hashlib
  │
  └── dashboard/app.py
      ├── streamlit
      ├── plotly
      ├── requests
      └── api/main.py
          ├── fastapi
          ├── uvicorn
          ├── database/helpers.py
          │   └── pymongo
          ├── correlation/
          │   └── networkx
          ├── ml_models/
          │   ├── tensorflow
          │   ├── scikit-learn
          │   └── numpy
          ├── features/
          │   └── pandas
          └── reports/
              ├── reportlab
              └── python-docx
```

---

**Architecture Version:** 2.0  
**Last Updated:** December 2025  
**Status:** Production Ready
