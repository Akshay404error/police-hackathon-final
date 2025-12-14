# KANDARI - Functional Requirements Specification

## Document Information

**Project:** KANDARI - TOR Network Monitor & Trace System  
**Version:** 2.0  
**Date:** December 2025  
**Status:** Production Ready

---

## 1. System Overview

### 1.1 Purpose
KANDARI is a professional TOR network monitoring and trace analysis system designed for law enforcement investigations. It provides real-time network monitoring, ML-powered anomaly detection, incident investigation capabilities, and comprehensive forensic reporting.

### 1.2 Scope
The system monitors TOR network metadata, analyzes relay characteristics, correlates incident data, and generates forensic reports while maintaining ethical standards and metadata-only approach.

### 1.3 Target Users
- Law enforcement investigators
- Network security researchers
- Cybersecurity analysts
- Forensic specialists

---

## 2. Functional Requirements

### 2.1 User Authentication (FR-AUTH)

#### FR-AUTH-001: User Registration
**Priority:** High  
**Description:** System shall allow new users to create accounts with face verification.

**Requirements:**
- User provides username and password
- System captures photo via webcam
- System detects face using OpenCV
- System validates face detection success
- System hashes password using SHA-256
- System stores user credentials in `data/users/users.json`
- System stores face photo in `data/photos/`

**Acceptance Criteria:**
- User can successfully create account with valid credentials
- Face photo is captured and stored
- Password is hashed before storage
- Duplicate usernames are rejected

---

#### FR-AUTH-002: User Login
**Priority:** High  
**Description:** System shall authenticate users with username, password, and face verification.

**Requirements:**
- User enters username and password
- System captures photo via webcam
- System verifies face detection
- System validates password hash
- System creates session on success
- System logs activity to `data/activity_logs/user_activity.json`

**Acceptance Criteria:**
- Valid credentials grant access
- Invalid credentials are rejected
- Face verification is mandatory
- All login attempts are logged

---

#### FR-AUTH-003: Activity Logging
**Priority:** Medium  
**Description:** System shall log all user activities for audit trail.

**Requirements:**
- Log timestamp for each action
- Log username
- Log action type (login, logout, investigation, report generation)
- Store logs in JSON format
- Maintain chronological order

**Acceptance Criteria:**
- All user actions are logged
- Logs are timestamped
- Logs are persistent

---

### 2.2 Network Monitoring (FR-MON)

#### FR-MON-001: Real-Time Network Overview
**Priority:** High  
**Description:** System shall display real-time TOR network statistics.

**Requirements:**
- Display total relay count
- Display exit node count
- Display guard node count
- Display middle node count
- Show percentage distribution
- Update every 30 seconds (if auto-refresh enabled)

**Acceptance Criteria:**
- Statistics are accurate
- Percentages sum to 100%
- Auto-refresh works correctly
- Data updates without page reload

---

#### FR-MON-002: Global Relay Map
**Priority:** High  
**Description:** System shall display global map showing relay distribution.

**Requirements:**
- Plot relays on world map by coordinates
- Color-code by country
- Show relay count per country
- Interactive map (zoom, pan)
- Display relay details on hover

**Acceptance Criteria:**
- All relays with coordinates are plotted
- Map is interactive
- Country colors are distinct
- Hover shows relay information

---

#### FR-MON-003: Country Distribution
**Priority:** Medium  
**Description:** System shall show relay distribution by country.

**Requirements:**
- Display top 10 countries by relay count
- Show count and percentage for each
- Sort by relay count (descending)
- Visual chart representation

**Acceptance Criteria:**
- Top 10 countries displayed
- Counts are accurate
- Chart is readable

---

#### FR-MON-004: Role Distribution
**Priority:** Medium  
**Description:** System shall show distribution of relay roles.

**Requirements:**
- Display exit node count
- Display guard node count
- Display middle node count
- Show as pie chart
- Include percentages

**Acceptance Criteria:**
- All three roles displayed
- Percentages sum to 100%
- Chart is clear

---

### 2.3 Incident Investigation (FR-INV)

#### FR-INV-001: Incident Input
**Priority:** High  
**Description:** System shall accept incident details for investigation.

**Requirements:**
- Accept incident date
- Accept incident time
- Accept identifier type (IP, fingerprint, nickname)
- Accept exit node identifier
- Validate all inputs
- Provide helpful tooltips

**Acceptance Criteria:**
- All fields are validated
- Invalid inputs show error messages
- Tooltips provide guidance
- Form is user-friendly

---

#### FR-INV-002: Trace Analysis
**Priority:** High  
**Description:** System shall analyze TOR paths for incident investigation.

**Requirements:**
- Query database for relays active at incident time
- Build network graph
- Find possible entry nodes
- Calculate probable paths (Entry → Middle → Exit)
- Calculate confidence scores for each path
- Rank paths by confidence
- Return top 10 paths

**Acceptance Criteria:**
- Analysis completes within 10 seconds
- Paths are valid (Entry → Middle → Exit)
- Confidence scores are between 0 and 1
- Top 10 paths are returned

---

#### FR-INV-003: Confidence Scoring
**Priority:** High  
**Description:** System shall calculate confidence scores for path correlation.

**Requirements:**
- Calculate stability score (30% weight)
- Calculate bandwidth score (20% weight)
- Calculate geographic score (20% weight)
- Calculate ML score (30% weight)
- Combine weighted scores
- Classify as HIGH (>0.7), MEDIUM (0.4-0.7), LOW (<0.4)

**Acceptance Criteria:**
- All factors are calculated
- Weights sum to 100%
- Final score is 0-1
- Classification is correct

---

#### FR-INV-004: Results Display
**Priority:** High  
**Description:** System shall display investigation results clearly.

**Requirements:**
- Show total paths analyzed
- Show high/medium/low confidence counts
- Show average confidence score
- Display top 10 paths with details
- Show Guard, Middle, Exit node info for each path
- Show owner/contact if available
- Show score breakdown
- Allow path expansion/collapse

**Acceptance Criteria:**
- All metrics are displayed
- Path details are complete
- Owner information shows when available
- UI is intuitive

---

### 2.4 Network Analytics (FR-ANA)

#### FR-ANA-001: Bandwidth Distribution
**Priority:** Medium  
**Description:** System shall show bandwidth distribution across relays.

**Requirements:**
- Calculate bandwidth ranges
- Count relays in each range
- Display as histogram
- Show average bandwidth
- Show total bandwidth

**Acceptance Criteria:**
- Distribution is accurate
- Chart is readable
- Statistics are correct

---

#### FR-ANA-002: Uptime Distribution
**Priority:** Medium  
**Description:** System shall show uptime distribution across relays.

**Requirements:**
- Calculate uptime ranges
- Count relays in each range
- Display as bar chart
- Show average uptime

**Acceptance Criteria:**
- Distribution is accurate
- Chart is clear
- Average is correct

---

#### FR-ANA-003: Relay Search
**Priority:** Medium  
**Description:** System shall allow searching for specific relays.

**Requirements:**
- Accept search query
- Search by nickname, IP, fingerprint
- Filter results in real-time
- Display matching relays
- Show count of results

**Acceptance Criteria:**
- Search is case-insensitive
- Results update instantly
- All matching relays shown
- Result count is accurate

---

#### FR-ANA-004: Detailed Node Table
**Priority:** Medium  
**Description:** System shall display detailed relay information in table format.

**Requirements:**
- Show nickname, address, country
- Show bandwidth, uptime, flags
- Display up to 50 relays
- Allow scrolling for more
- Show total count

**Acceptance Criteria:**
- All columns are populated
- Data is accurate
- Table is sortable
- Pagination works

---

### 2.5 Reporting (FR-REP)

#### FR-REP-001: Report Generation
**Priority:** High  
**Description:** System shall generate forensic reports in multiple formats.

**Requirements:**
- Support PDF format
- Support CSV format
- Support TXT format
- Support Markdown format
- Support JSON format
- Support DOCX format
- Include all investigation details
- Include timestamp and metadata

**Acceptance Criteria:**
- All 6 formats are supported
- Reports contain complete information
- Files are downloadable
- Formatting is correct

---

#### FR-REP-002: Report Content
**Priority:** High  
**Description:** Reports shall include comprehensive investigation information.

**Requirements:**
- Executive summary
- Incident details
- Correlation analysis
- Probable paths with confidence scores
- Network statistics
- Timestamp and investigator info
- Metadata-only disclaimer

**Acceptance Criteria:**
- All sections are included
- Information is accurate
- Disclaimer is present
- Report is professional

---

### 2.6 Data Management (FR-DATA)

#### FR-DATA-001: Sample Data Population
**Priority:** High  
**Description:** System shall support populating database with sample data.

**Requirements:**
- Generate 100 sample relays
- Include realistic attributes (bandwidth, uptime, flags)
- Distribute across countries
- Assign random coordinates
- Store in MongoDB
- Verify insertion

**Acceptance Criteria:**
- 100 relays are created
- All attributes are populated
- Data is stored successfully
- Verification confirms count

---

#### FR-DATA-002: Custom IP Addition
**Priority:** Medium  
**Description:** System shall allow adding custom IP addresses for testing.

**Requirements:**
- Accept IP address
- Accept owner name
- Generate relay entry
- Store in database
- Verify insertion

**Acceptance Criteria:**
- Custom IP is added
- Owner name is stored
- IP is searchable
- Investigation works with custom IP

---

#### FR-DATA-003: Real TOR Data Collection
**Priority:** High  
**Description:** System shall support automated extraction of TOR relay and node details from live TOR network.

**Requirements:**
- Connect to TOR directory servers automatically
- Fetch relay consensus in real-time
- Parse relay descriptors and extract metadata
- Extract node details (bandwidth, uptime, flags, location)
- Store in database with timestamps
- Schedule periodic updates
- Handle connection failures gracefully

**Acceptance Criteria:**
- Connection to TOR network succeeds
- Data is fetched automatically
- Parsing is accurate (100% of valid relays)
- Storage is successful
- Updates run on schedule
- Errors are logged and handled

---

### 2.7 Advanced TOR Analysis (FR-TOR)

#### FR-TOR-001: Node Correlation
**Priority:** High  
**Description:** System shall perform time-based matching of entry and exit nodes to analyze traffic flow.

**Requirements:**
- Accept incident timestamp
- Query relays active at that time
- Match entry nodes with exit nodes based on timing
- Analyze traffic flow patterns
- Calculate temporal correlation scores
- Consider network latency and path delays
- Generate correlation matrix
- Rank correlations by probability

**Acceptance Criteria:**
- Time-based matching is accurate
- All active relays at timestamp are considered
- Correlation scores are meaningful (0-1 range)
- Traffic flow analysis is complete
- Results are ranked by probability
- Analysis completes within 10 seconds

---

#### FR-TOR-002: Entry Node Identification
**Priority:** High  
**Description:** System shall identify entry/guard nodes with improving accuracy as more exit nodes are analyzed.

**Requirements:**
- Track all identified exit nodes
- Build entry node probability model
- Update model with each new exit node
- Calculate confidence scores for entry nodes
- Use historical patterns for improvement
- Apply machine learning for pattern recognition
- Provide accuracy metrics
- Show improvement over time

**Acceptance Criteria:**
- Entry node identification works
- Accuracy improves with more data
- Confidence scores are calculated
- ML model learns from patterns
- Accuracy metrics are displayed
- System shows improvement trend

---

#### FR-TOR-003: Network Path Mapping
**Priority:** High  
**Description:** System shall provide visual network path mapping for TOR circuits.

**Requirements:**
- Display Entry → Middle → Exit path visually
- Show geographic routing on map
- Indicate relay countries and locations
- Display path latency and bandwidth
- Color-code by confidence level
- Show multiple probable paths
- Interactive path selection
- Export path diagrams

**Acceptance Criteria:**
- Paths are visualized clearly
- Geographic routing is accurate
- All relay details are shown
- Confidence levels are color-coded
- Multiple paths can be compared
- Diagrams are exportable

---

#### FR-TOR-004: Timeline Reconstruction
**Priority:** High  
**Description:** System shall reconstruct timeline of network events for forensic analysis.

**Requirements:**
- Create chronological timeline of events
- Show relay availability over time
- Display entry/exit node changes
- Mark significant events (relay joins/leaves)
- Calculate time windows for correlation
- Show confidence scores over time
- Interactive timeline navigation
- Export timeline data

**Acceptance Criteria:**
- Timeline is chronologically accurate
- All events are captured
- Time windows are calculated correctly
- Confidence scores are time-based
- Timeline is interactive
- Data is exportable

---

#### FR-TOR-005: PCAP/Network Log Integration
**Priority:** Medium  
**Description:** System shall integrate PCAP and network logs for real-time correlation.

**Requirements:**
- Accept PCAP file uploads
- Parse network packet captures
- Extract timing information
- Correlate with TOR relay data
- Match timestamps with relay activity
- Identify TOR traffic patterns
- Generate correlation reports
- Support real-time log streaming

**Acceptance Criteria:**
- PCAP files are parsed correctly
- Timing extraction is accurate
- Correlation with relay data works
- TOR traffic is identified
- Reports are comprehensive
- Real-time streaming supported

---

#### FR-TOR-006: Guard Node Pinpointing
**Priority:** High  
**Description:** System shall reliably pinpoint entry/guard nodes with high confidence.

**Requirements:**
- Analyze entry node selection patterns
- Apply TOR path selection algorithm
- Calculate guard node probabilities
- Use bandwidth and uptime weighting
- Consider geographic distribution
- Apply ML confidence scoring
- Provide reliability metrics
- Show top N most probable guard nodes

**Acceptance Criteria:**
- Guard node identification is reliable
- TOR algorithm is correctly implemented
- Probabilities are accurate
- ML scoring enhances confidence
- Reliability metrics are provided
- Top guard nodes are ranked

---

### 2.8 User Interface (FR-UI)

#### FR-UI-001: Black Theme
**Priority:** High  
**Description:** System shall use pure black background theme.

**Requirements:**
- Background color: #000000
- Text color: #FFFFFF
- Headers color: #60A5FA (blue)
- Consistent across all views
- High contrast for readability

**Acceptance Criteria:**
- All pages have black background
- All text is readable
- Theme is consistent
- No white backgrounds

---

#### FR-UI-002: Icons and Visual Enhancements
**Priority:** Medium  
**Description:** System shall use icons for better user experience.

**Requirements:**
- Icons for all major sections
- Icons for metrics
- Icons for buttons
- Icons for messages (success, error, warning, info)
- Consistent icon style

**Acceptance Criteria:**
- Icons are visible
- Icons are meaningful
- Style is consistent
- Enhances usability

---

#### FR-UI-003: Error Handling
**Priority:** High  
**Description:** System shall provide clear, helpful error messages.

**Requirements:**
- Contextual error messages
- Suggested solutions
- Expandable troubleshooting guides
- Code examples where applicable
- Color-coded by severity

**Acceptance Criteria:**
- Errors are clear
- Solutions are provided
- Users can resolve issues
- No generic errors

---

#### FR-UI-004: Help and Tooltips
**Priority:** Medium  
**Description:** System shall provide contextual help throughout.

**Requirements:**
- Tooltips on all input fields
- Help icons where needed
- Info boxes for guidance
- Sample values provided
- Clear instructions

**Acceptance Criteria:**
- All inputs have help text
- Tooltips are informative
- Guidance is clear
- Examples are helpful

---

### 2.8 System Status (FR-SYS)

#### FR-SYS-001: Health Monitoring
**Priority:** High  
**Description:** System shall monitor and display component health.

**Requirements:**
- Check API server status
- Check database connection
- Check ML model status
- Display in sidebar
- Update in real-time

**Acceptance Criteria:**
- All components monitored
- Status is accurate
- Updates are real-time
- Display is clear

---

#### FR-SYS-002: Auto-Refresh
**Priority:** Medium  
**Description:** System shall support automatic data refresh.

**Requirements:**
- Toggle auto-refresh on/off
- Refresh every 30 seconds
- Clear cache on refresh
- Update all views
- Show refresh indicator

**Acceptance Criteria:**
- Toggle works
- Refresh interval is 30s
- Data updates correctly
- No performance issues

---

## 3. Non-Functional Requirements

### 3.1 Performance (NFR-PERF)

#### NFR-PERF-001: Response Time
**Priority:** High  
**Description:** System shall respond to user actions within acceptable timeframes.

**Requirements:**
- Page load: < 3 seconds
- Investigation analysis: < 10 seconds
- Report generation: < 5 seconds
- Map rendering: < 2 seconds

**Acceptance Criteria:**
- All operations meet time limits
- No timeout errors
- Smooth user experience

---

#### NFR-PERF-002: Scalability
**Priority:** Medium  
**Description:** System shall handle increasing data volumes.

**Requirements:**
- Support up to 10,000 relays
- Support up to 100 concurrent users
- Database queries optimized
- Efficient data structures

**Acceptance Criteria:**
- Performance maintained with 10K relays
- No degradation with multiple users
- Queries are fast

---

### 3.2 Security (NFR-SEC)

#### NFR-SEC-001: Authentication Security
**Priority:** High  
**Description:** System shall implement secure authentication.

**Requirements:**
- Password hashing (SHA-256)
- Face verification mandatory
- Session management
- Activity logging
- No plain-text passwords

**Acceptance Criteria:**
- Passwords are hashed
- Face verification works
- Sessions are secure
- Logs are complete

---

#### NFR-SEC-002: Data Privacy
**Priority:** High  
**Description:** System shall protect user privacy and data.

**Requirements:**
- Metadata-only collection
- No payload capture
- No URL logging
- No user tracking
- Local data storage

**Acceptance Criteria:**
- Only metadata collected
- No sensitive data stored
- Privacy maintained
- Ethical standards met

---

### 3.3 Usability (NFR-USE)

#### NFR-USE-001: User Interface
**Priority:** High  
**Description:** System shall provide intuitive, user-friendly interface.

**Requirements:**
- Clear navigation
- Consistent layout
- Helpful error messages
- Tooltips and guidance
- Professional appearance

**Acceptance Criteria:**
- Users can navigate easily
- Interface is intuitive
- Errors are helpful
- Looks professional

---

#### NFR-USE-002: Documentation
**Priority:** Medium  
**Description:** System shall provide comprehensive documentation.

**Requirements:**
- README with quick start
- Technical stack documentation
- Architecture documentation
- How it works guide
- Quick start commands

**Acceptance Criteria:**
- All docs are complete
- Instructions are clear
- Examples are provided
- Easy to follow

---

### 3.4 Reliability (NFR-REL)

#### NFR-REL-001: Error Handling
**Priority:** High  
**Description:** System shall handle errors gracefully.

**Requirements:**
- Catch all exceptions
- Provide meaningful messages
- Suggest solutions
- Log errors
- No crashes

**Acceptance Criteria:**
- No unhandled exceptions
- Errors are logged
- System remains stable
- Users can recover

---

#### NFR-REL-002: Data Integrity
**Priority:** High  
**Description:** System shall maintain data integrity.

**Requirements:**
- Validate all inputs
- Prevent duplicate entries
- Maintain referential integrity
- Backup capability
- Transaction support

**Acceptance Criteria:**
- Data is consistent
- No duplicates
- Integrity maintained
- Backups work

---

### 3.5 Maintainability (NFR-MAIN)

#### NFR-MAIN-001: Code Quality
**Priority:** Medium  
**Description:** System shall maintain high code quality.

**Requirements:**
- Modular architecture
- Clear separation of concerns
- Type hints
- Comprehensive logging
- Reusable components

**Acceptance Criteria:**
- Code is modular
- Components are reusable
- Logging is comprehensive
- Easy to maintain

---

#### NFR-MAIN-002: Extensibility
**Priority:** Medium  
**Description:** System shall support future enhancements.

**Requirements:**
- Plugin architecture
- Configurable settings
- API-based design
- Database abstraction
- Feature toggles

**Acceptance Criteria:**
- New features can be added
- Configuration is flexible
- APIs are documented
- Extensions are possible

---

## 4. System Constraints

### 4.1 Technical Constraints
- **Platform:** Windows 10/11
- **Python Version:** 3.10+
- **Database:** MongoDB
- **Memory:** Minimum 4GB RAM
- **Storage:** Minimum 2GB disk space

### 4.2 Operational Constraints
- **Network:** Internet connection for real TOR data (optional)
- **Webcam:** Required for face verification
- **Browser:** Modern browser (Chrome, Firefox, Edge)

### 4.3 Ethical Constraints
- **Metadata Only:** No payload or content capture
- **No Deanonymization:** Does not break TOR anonymity
- **Law Enforcement Use:** Designed for legitimate investigations
- **Transparency:** Clear disclaimers and documentation

---

## 5. Acceptance Criteria

### 5.1 System Acceptance
- All functional requirements implemented
- All non-functional requirements met
- All tests passed
- Documentation complete
- Demo successful

### 5.2 User Acceptance
- Users can perform all tasks
- Interface is intuitive
- Performance is acceptable
- Errors are helpful
- System is stable

---

## 6. Future Enhancements

### 6.1 Planned Features
- Proxy chain integration
- Advanced ML models
- Real-time alerts
- Multi-user collaboration
- Enhanced reporting

### 6.2 Potential Improvements
- Cloud deployment
- Mobile interface
- API rate limiting
- Advanced analytics
- Integration with other tools

---

## 7. Glossary

**TOR:** The Onion Router - anonymity network  
**Relay:** TOR network node  
**Exit Node:** Final relay before internet  
**Guard Node:** Entry relay  
**Middle Node:** Intermediate relay  
**Fingerprint:** Unique relay identifier  
**Consensus:** Network state snapshot  
**Metadata:** Data about data (not content)  
**Correlation:** Path analysis and matching  
**Confidence Score:** Probability measure (0-1)

---

## 8. References

- TOR Project Documentation
- MongoDB Documentation
- Streamlit Documentation
- FastAPI Documentation
- Python Security Best Practices

---

**Document Version:** 1.0  
**Last Updated:** December 2025  
**Status:** Approved  
**Next Review:** As needed for enhancements
