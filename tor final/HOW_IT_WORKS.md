# KANDARI - How It Works

## System Overview

KANDARI is a comprehensive TOR network monitoring and trace analysis system that combines real-time data collection, machine learning, and correlation analysis to assist law enforcement investigations.

## Core Workflow

### 1. System Startup

```
User runs: python start_api.py & streamlit run main.py
                    ↓
        ┌───────────┴───────────┐
        ▼                       ▼
   API Server              Dashboard
   (Port 8000)            (Port 8501)
        │                       │
        └───────────┬───────────┘
                    ▼
            MongoDB Connection
                    ▼
        System Ready for Use
```

**What Happens:**
1. API server initializes FastAPI application
2. Connects to MongoDB database
3. Loads ML models (if available)
4. Initializes correlation engine
5. Dashboard starts Streamlit server
6. Checks authentication
7. Displays login page

### 2. User Authentication

```
User → Login Page → Enter Credentials
                         ↓
                  Face Verification
                    (OpenCV)
                         ↓
                  Password Check
                    (SHA-256)
                         ↓
                  Activity Logged
                         ↓
                  Session Created
                         ↓
                Dashboard Access
```

**What Happens:**
1. User enters username and password
2. System captures photo using webcam
3. OpenCV detects face in photo
4. Password is hashed and compared
5. Activity is logged to JSON file
6. Session state is created
7. User gains dashboard access

### 3. Network Monitoring

```
TOR Network → Collector → Parse Data → MongoDB
                             ↓
                      Feature Extraction
                             ↓
                         ML Analysis
                             ↓
                      Dashboard Display
```

**What Happens:**

**Data Collection:**
1. System connects to TOR directory servers
2. Fetches relay consensus (list of all relays)
3. Downloads relay descriptors (detailed info)
4. Parses bandwidth, uptime, flags, location
5. Stores in MongoDB `tor_nodes` collection

**Feature Extraction:**
1. Extracts relay features (bandwidth, uptime, role)
2. Calculates temporal features (trends, variance)
3. Computes network features (topology, distribution)
4. Stores features for ML consumption

**ML Analysis:**
1. Feeds features to Autoencoder model
2. Calculates anomaly scores (0-1 scale)
3. Classifies severity (high/medium/low)
4. Stores scores in `ml_scores` collection

**Dashboard Display:**
1. Fetches data from API
2. Renders global map with relay locations
3. Shows statistics (total relays, exit nodes, etc.)
4. Displays country distribution chart
5. Updates every 30 seconds (if auto-refresh enabled)

### 4. Incident Investigation

```
User Input → API Request → Trace Analyzer
  (IP)                          ↓
                        Correlation Engine
                                ↓
                        Path Finding
                                ↓
                        Confidence Scoring
                                ↓
                        Results Display
```

**What Happens:**

**Step 1: User Input**
- User enters incident details:
  - Date and time
  - Exit node identifier (IP/fingerprint)
  - Identifier type

**Step 2: Data Retrieval**
- API queries MongoDB for relays active at incident time
- Filters by geographic proximity
- Retrieves ML anomaly scores

**Step 3: Path Correlation**
- Builds network graph using NetworkX
- Identifies possible entry nodes
- Calculates probable paths (Entry → Middle → Exit)
- Uses TOR path selection algorithm

**Step 4: Confidence Scoring**
- **Stability Score** (30%): How stable the relay is
- **Bandwidth Score** (20%): Sufficient bandwidth for path
- **Geographic Score** (20%): Location plausibility
- **ML Score** (30%): Anomaly detection confidence

**Step 5: Path Ranking**
- Sorts paths by confidence score
- Returns top 10 most probable paths
- Displays in dashboard with details

### 5. Anomaly Detection

```
Relay Data → Feature Engineering → ML Model
                                       ↓
                                Anomaly Score
                                       ↓
                              Severity Classification
                                       ↓
                              Dashboard Display
```

**What Happens:**

**Feature Engineering:**
1. Extracts bandwidth metrics
2. Calculates uptime statistics
3. Analyzes flag patterns
4. Computes normalized scores

**ML Scoring (Heuristic Model):**
```python
# Normalize features (0-1 scale)
bandwidth_score = min(bandwidth / 10000000, 1.0)
uptime_score = min(uptime / 2592000, 1.0)
flags_score = len(flags) / 10.0

# Calculate normal score
normal_score = (bandwidth_score + uptime_score + flags_score) / 3.0

# Anomaly is inverse of normal
anomaly_score = 1.0 - normal_score
```

**Severity Classification:**
- **High** (score > 0.7): Suspicious relay
- **Medium** (0.4 < score ≤ 0.7): Moderate concern
- **Low** (score ≤ 0.4): Normal relay

**Dashboard Display:**
1. Shows anomaly distribution chart
2. Lists top anomalies in table
3. Displays severity breakdown
4. Allows filtering and sorting

### 6. Network Analytics

```
MongoDB → API → Data Processing → Visualization
                                        ↓
                                   Dashboard
```

**What Happens:**

**Data Processing:**
1. Fetches all relay data from MongoDB
2. Aggregates by bandwidth ranges
3. Groups by uptime buckets
4. Calculates distributions

**Visualization:**
1. **Bandwidth Distribution**: Histogram showing relay bandwidth ranges
2. **Uptime Distribution**: Bar chart of relay uptime
3. **Node Statistics**: Count of relays by role (Exit/Guard/Middle)
4. **Detailed Table**: Sortable table with all relay information

### 7. Report Generation

```
User Request → API → Report Generator → Format Selection
                                              ↓
                                        PDF/CSV/TXT/MD/JSON/DOCX
                                              ↓
                                        File Download
```

**What Happens:**

**Data Collection:**
1. Gathers incident details
2. Retrieves correlation results
3. Fetches ML scores
4. Compiles network statistics

**Report Generation:**
1. **PDF**: Professional report with charts (ReportLab)
2. **CSV**: Tabular data for analysis
3. **TXT**: Plain text summary
4. **Markdown**: Formatted documentation
5. **JSON**: Structured data export
6. **DOCX**: Word document with formatting

**Content Included:**
- Executive summary
- Incident details
- Correlation analysis
- Probable paths with confidence scores
- ML anomaly scores
- Network statistics
- Timestamp and metadata

### 8. Real-Time Updates

```
Dashboard → Auto-Refresh (30s) → API Request
                                      ↓
                                  MongoDB Query
                                      ↓
                                  Fresh Data
                                      ↓
                                  UI Update
```

**What Happens:**
1. User enables "Auto-refresh (30s)" checkbox
2. Dashboard sets up refresh timer
3. Every 30 seconds:
   - Clears cache
   - Fetches latest data from API
   - Updates all visualizations
   - Refreshes statistics
4. User sees live network changes

## Data Flow Examples

### Example 1: New Relay Added to Network

```
1. TOR Network adds new relay
2. Collector fetches updated consensus
3. New relay data stored in MongoDB
4. Feature extractor processes relay
5. ML model scores relay
6. Dashboard auto-refresh shows new relay
7. Map updates with new location
8. Statistics increment total count
```

### Example 2: Investigating an Incident

```
1. Investigator receives incident report
2. Opens KANDARI dashboard
3. Navigates to "Incident Investigation"
4. Enters:
   - Date: 2025-12-14
   - Time: 15:30
   - Identifier: 192.168.0.0 (IP)
5. Clicks "Run Trace Analysis"
6. System:
   - Queries relays active at 15:30
   - Builds network graph
   - Finds paths ending at 192.168.0.0
   - Calculates confidence scores
   - Ranks paths
7. Dashboard displays:
   - Top 10 probable paths
   - Confidence scores (0-1)
   - Entry/Middle/Exit nodes
   - Geographic info
8. Investigator reviews results
9. Generates PDF report
10. Downloads for case file
```

### Example 3: Anomaly Detection

```
1. System continuously monitors network
2. New relay appears with unusual characteristics:
   - Very high bandwidth (suspicious)
   - Very low uptime (new relay)
   - Few flags (not well-established)
3. Feature extractor processes relay
4. ML model calculates:
   - bandwidth_score = 0.95 (high)
   - uptime_score = 0.05 (low)
   - flags_score = 0.20 (few flags)
   - normal_score = 0.40
   - anomaly_score = 0.60 (MEDIUM)
5. Relay flagged as medium severity
6. Appears in "Anomaly Detection" view
7. Investigator reviews relay
8. Determines if further investigation needed
```

## Key Algorithms

### 1. Path Correlation Algorithm

```python
def find_probable_paths(exit_node, timestamp):
    # 1. Get active relays at timestamp
    active_relays = get_relays_at_time(timestamp)
    
    # 2. Build network graph
    graph = build_network_graph(active_relays)
    
    # 3. Find possible entry nodes
    entry_nodes = filter_entry_nodes(active_relays)
    
    # 4. For each entry node
    paths = []
    for entry in entry_nodes:
        # Find paths: entry → middle → exit
        possible_paths = find_all_paths(graph, entry, exit_node)
        
        for path in possible_paths:
            # Calculate confidence
            confidence = calculate_confidence(path)
            paths.append((path, confidence))
    
    # 5. Sort by confidence
    paths.sort(key=lambda x: x[1], reverse=True)
    
    # 6. Return top 10
    return paths[:10]
```

### 2. Confidence Scoring Algorithm

```python
def calculate_confidence(path):
    entry, middle, exit = path
    
    # Stability (30%)
    stability = (
        entry.uptime_percentage * 0.4 +
        middle.uptime_percentage * 0.3 +
        exit.uptime_percentage * 0.3
    )
    
    # Bandwidth (20%)
    min_bandwidth = min(entry.bandwidth, middle.bandwidth, exit.bandwidth)
    bandwidth_score = min(min_bandwidth / 10000000, 1.0)
    
    # Geography (20%)
    geo_score = calculate_geographic_plausibility(path)
    
    # ML Score (30%)
    ml_score = (
        (1 - entry.anomaly_score) * 0.4 +
        (1 - middle.anomaly_score) * 0.3 +
        (1 - exit.anomaly_score) * 0.3
    )
    
    # Weighted sum
    confidence = (
        stability * 0.30 +
        bandwidth_score * 0.20 +
        geo_score * 0.20 +
        ml_score * 0.30
    )
    
    return confidence
```

### 3. Anomaly Detection Algorithm

```python
def detect_anomaly(relay):
    # Extract features
    bandwidth = relay.bandwidth
    uptime = relay.uptime
    flags = relay.flags
    
    # Normalize (0-1 scale)
    bandwidth_norm = min(bandwidth / 10000000, 1.0)
    uptime_norm = min(uptime / 2592000, 1.0)
    flags_norm = min(len(flags) / 10.0, 1.0)
    
    # Calculate normal score
    normal_score = (bandwidth_norm + uptime_norm + flags_norm) / 3.0
    
    # Anomaly is inverse
    anomaly_score = 1.0 - normal_score
    
    # Classify severity
    if anomaly_score > 0.7:
        severity = "high"
    elif anomaly_score > 0.4:
        severity = "medium"
    else:
        severity = "low"
    
    return anomaly_score, severity
```

## System States

### State 1: Idle
- API server running
- Dashboard waiting for user
- MongoDB connected
- No active analysis

### State 2: Authenticated
- User logged in
- Session active
- Activity being logged
- Dashboard accessible

### State 3: Monitoring
- Auto-refresh enabled
- Fetching data every 30s
- Updating visualizations
- Real-time network view

### State 4: Analyzing
- Investigation in progress
- Correlation engine running
- Path finding active
- Results being generated

### State 5: Reporting
- Report generation in progress
- Data being compiled
- Format being created
- File being prepared

## Error Handling

### Database Connection Failure
```
MongoDB unavailable
    ↓
System continues with sample data
    ↓
Warning displayed to user
    ↓
Functionality limited but usable
```

### ML Model Loading Failure
```
Model file not found
    ↓
Fallback to heuristic scoring
    ↓
System continues normally
    ↓
Anomaly detection still works
```

### API Request Failure
```
API unreachable
    ↓
Dashboard shows error message
    ↓
Retry mechanism activates
    ↓
User notified of issue
```

## Performance Optimizations

### 1. Caching
- API responses cached for 5 minutes
- Reduces database queries
- Improves response time

### 2. Indexing
- MongoDB indexes on fingerprint, timestamp
- Faster queries
- Improved search performance

### 3. Lazy Loading
- Data loaded on-demand
- Reduces initial load time
- Better user experience

### 4. Async Processing
- API uses async/await
- Non-blocking operations
- Better concurrency

## Security Measures

### 1. Authentication
- Mandatory face verification
- Password hashing (SHA-256)
- Session management
- Activity logging

### 2. Data Protection
- Metadata-only collection
- No payload capture
- No URL logging
- No user tracking

### 3. Access Control
- Login required for all features
- Session timeout
- Activity audit trail

## Ethical Considerations

### What KANDARI Does:
✅ Monitors TOR network metadata
✅ Analyzes relay characteristics
✅ Correlates incident data
✅ Generates forensic reports

### What KANDARI Does NOT Do:
❌ Deanonymize TOR users
❌ Capture user traffic
❌ Break TOR encryption
❌ Track individual users

### Metadata-Only Approach:
- Only relay information collected
- No payload data
- No user identifiers
- Ethical investigation tool

---

**How It Works Version:** 2.0  
**Last Updated:** December 2025  
**Status:** Production Ready
