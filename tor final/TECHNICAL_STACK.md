# KANDARI - Technical Stack

## Core Technologies

### Programming Language
- **Python 3.10+**
  - Modern async/await support
  - Type hints
  - Comprehensive standard library

## Frontend Stack

### Web Framework
- **Streamlit 1.28+**
  - Rapid UI development
  - Real-time updates
  - Interactive widgets
  - Custom CSS theming

### Data Visualization
- **Plotly 5.17+**
  - Interactive charts
  - Geographic maps
  - Real-time updates
  - Choropleth maps

- **Matplotlib 3.8+**
  - Statistical plots
  - Custom visualizations

### UI Components
- Custom CSS for black theme
- Streamlit native widgets
- Responsive layouts

## Backend Stack

### API Framework
- **FastAPI 0.104+**
  - High performance
  - Automatic API documentation
  - Type validation
  - Async support

- **Uvicorn**
  - ASGI server
  - Production-ready
  - Hot reload support

### API Features
- 9 REST endpoints
- CORS middleware
- Request validation (Pydantic)
- Error handling
- Background tasks

## Database

### Primary Database
- **MongoDB 6.0+**
  - Document-based storage
  - Flexible schema
  - High performance
  - Aggregation pipeline

### Collections
- `tor_nodes` - TOR relay data
- `tor_snapshots` - Network snapshots
- `traffic_events` - Events and incidents
- `ml_scores` - Anomaly scores

### Database Driver
- **PyMongo 4.5+**
  - Official MongoDB driver
  - Connection pooling
  - Async support

## Machine Learning

### Deep Learning
- **TensorFlow 2.14+**
  - Neural networks
  - Model training
  - Inference

### ML Models
- **Autoencoder**
  - Unsupervised anomaly detection
  - Feature learning
  - Dimensionality reduction

- **LSTM**
  - Temporal pattern learning
  - Sequence prediction
  - Time series analysis

### ML Libraries
- **scikit-learn 1.3+**
  - Data preprocessing
  - Feature scaling
  - Model evaluation

- **NumPy 1.24+**
  - Numerical computing
  - Array operations

- **Pandas 2.1+**
  - Data manipulation
  - Time series
  - DataFrames

## Authentication & Security

### Face Verification
- **OpenCV (opencv-python) 4.8+**
  - Face detection
  - Image processing
  - Haar cascades

- **Pillow (PIL) 10.1+**
  - Image manipulation
  - Format conversion

### Security
- **hashlib** (built-in)
  - SHA-256 password hashing
  - Secure storage

- **JSON** (built-in)
  - User data storage
  - Activity logging

## Network & TOR

### TOR Integration
- **Stem 1.8+**
  - TOR controller library
  - Directory protocol
  - Relay information

### Network Analysis
- **NetworkX 3.2+**
  - Graph analysis
  - Path finding
  - Network topology

## Reporting

### PDF Generation
- **ReportLab 4.0+**
  - Professional PDFs
  - Charts and tables
  - Custom layouts

### Document Generation
- **python-docx 1.1+**
  - Word document creation
  - Formatted reports

### Data Export
- **CSV** (built-in)
  - Tabular data export

- **JSON** (built-in)
  - Structured data export

- **Markdown**
  - Human-readable reports

## Development Tools

### Code Quality
- **Type Hints**
  - Static type checking
  - Better IDE support

- **Logging**
  - Comprehensive logging
  - Error tracking
  - Debug support

### Configuration
- **YAML**
  - Configuration files
  - Settings management

## Deployment

### Server
- **Uvicorn**
  - ASGI server
  - Production deployment

- **Streamlit Server**
  - Built-in web server
  - Auto-reload

### Process Management
- Windows batch scripts
- Multi-process support

## Data Processing

### Data Manipulation
- **Pandas 2.1+**
  - DataFrames
  - Time series
  - Aggregations

- **NumPy 1.24+**
  - Array operations
  - Mathematical functions

### Feature Engineering
- Custom feature extractors
- Temporal features
- Network features
- Relay features

## Correlation Engine

### Analysis
- **NetworkX 3.2+**
  - Graph algorithms
  - Path correlation

### Custom Modules
- Path correlator
- Trace analyzer
- Confidence scoring

## System Requirements

### Minimum
- Python 3.10+
- 4GB RAM
- 2GB disk space
- Windows 10/11

### Recommended
- Python 3.11
- 8GB RAM
- 5GB disk space
- SSD storage

### Optional
- MongoDB server
- Internet connection (for real TOR data)

## Dependencies Summary

### Core Dependencies
```
streamlit>=1.28.0
fastapi>=0.104.0
uvicorn>=0.24.0
pymongo>=4.5.0
pandas>=2.1.0
numpy>=1.24.0
tensorflow>=2.14.0
scikit-learn>=1.3.0
networkx>=3.2.0
opencv-python>=4.8.0
pillow>=10.1.0
reportlab>=4.0.0
python-docx>=1.1.0
stem>=1.8.0
plotly>=5.17.0
matplotlib>=3.8.0
```

### Total Package Count
- **20+ Python packages**
- All available via pip
- Tested and stable versions

## Architecture Patterns

### Design Patterns
- **MVC Pattern**: Separation of concerns
- **Repository Pattern**: Database abstraction
- **Factory Pattern**: Object creation
- **Observer Pattern**: Real-time updates

### Code Organization
- Modular architecture
- Clear separation of concerns
- Reusable components
- Type-safe interfaces

## Performance

### Optimization
- Async/await for I/O
- Database indexing
- Caching strategies
- Lazy loading

### Scalability
- Horizontal scaling ready
- Database sharding support
- Load balancing capable

## Security Features

### Authentication
- Face verification
- Password hashing
- Session management
- Activity logging

### Data Protection
- Metadata-only collection
- No payload capture
- Secure storage
- Access control

## Integration Points

### APIs
- RESTful API (FastAPI)
- WebSocket support (future)
- Batch processing

### Data Sources
- TOR directory servers
- MongoDB database
- Sample datasets

### Export Formats
- PDF, CSV, TXT, MD, JSON, DOCX
- API responses (JSON)
- Database exports

## Technology Choices Rationale

### Why Streamlit?
- Rapid development
- Python-native
- Built-in widgets
- Easy deployment

### Why FastAPI?
- High performance
- Auto documentation
- Type safety
- Modern async

### Why MongoDB?
- Flexible schema
- Document-based
- High performance
- Easy scaling

### Why TensorFlow?
- Industry standard
- Comprehensive
- Production-ready
- Large community

## Future Technology Considerations

### Potential Additions
- Redis (caching)
- Celery (task queue)
- Docker (containerization)
- Kubernetes (orchestration)
- GraphQL (API alternative)

---

**Tech Stack Version:** 2.0  
**Last Updated:** December 2025  
**Status:** Production Ready
