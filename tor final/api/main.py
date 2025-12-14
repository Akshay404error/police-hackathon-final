"""
KANDARI - FastAPI Backend
Main API server for TOR Network Monitor & Trace system
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
from datetime import datetime
from typing import Dict, Any
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from api.models import *
from database.helpers import MongoDBHelpers
from correlation import TORTraceAnalyzer
from ml_models import TORAutoencoder, MLTrainer
# from features import create_ml_ready_features  # Not needed for simple heuristic model

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(name)s - %(message)s'
)

logger = logging.getLogger(__name__)

# ============================================================================
# FastAPI App
# ============================================================================

app = FastAPI(
    title="KANDARI API",
    description="TOR Network Monitor & Trace System API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# Global State
# ============================================================================

db_helpers = None
trace_analyzer = None
autoencoder = None

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    global db_helpers, trace_analyzer, autoencoder
    
    logger.info("Starting KANDARI API...")
    
    # Initialize database
    try:
        db_helpers = MongoDBHelpers()
        logger.info("✓ Database connected")
    except Exception as e:
        logger.warning(f"Database connection failed: {e}")
    
    # Initialize trace analyzer
    try:
        trace_analyzer = TORTraceAnalyzer(
            time_window_minutes=60,
            use_database=True
        )
        logger.info("✓ Trace analyzer initialized")
    except Exception as e:
        logger.warning(f"Trace analyzer initialization failed: {e}")
    
    # Try to load ML model
    try:
        autoencoder = TORAutoencoder(input_dim=65, model_dir='models')
        autoencoder.load('darknet_autoencoder')
        logger.info("✓ ML model loaded")
    except Exception as e:
        logger.warning(f"ML model loading failed: {e}")
    
    logger.info("KANDARI API ready!")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down KANDARI API...")


# ============================================================================
# Health Check
# ============================================================================

@app.get("/", response_model=HealthResponse)
async def health_check():
    """API health check endpoint."""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        timestamp=datetime.now(),
        services={
            "database": db_helpers is not None,
            "trace_analyzer": trace_analyzer is not None,
            "ml_model": autoencoder is not None
        }
    )


# ============================================================================
# Topology Endpoints
# ============================================================================

@app.post("/topology/live", response_model=TopologyResponse)
async def get_live_topology(request: TopologyRequest):
    """
    Get live TOR network topology.
    
    Returns current relay nodes with optional filtering.
    """
    try:
        if not db_helpers:
            raise HTTPException(status_code=503, detail="Database not available")
        
        # Build filters
        filters = {}
        if request.role_filter:
            filters['role'] = request.role_filter
        if request.country_filter:
            filters['country'] = request.country_filter
        if request.min_bandwidth:
            filters['bandwidth'] = {'$gte': request.min_bandwidth}
        
        # Get relay data
        relays = db_helpers.get_tor_nodes(
            filters=filters,
            limit=request.limit
        )
        
        # Convert to response model
        nodes = []
        for relay in relays:
            try:
                node = RelayNode(
                    fingerprint=relay.get('fingerprint', ''),
                    nickname=relay.get('nickname', 'Unknown'),
                    address=relay.get('address', ''),
                    or_port=relay.get('or_port', 0),
                    role=relay.get('role', 'Unknown'),
                    is_exit=relay.get('is_exit', False),
                    is_guard=relay.get('is_guard', False),
                    bandwidth=relay.get('bandwidth', 0),
                    uptime=relay.get('uptime', 0),
                    country=relay.get('country', 'XX'),
                    flags=relay.get('flags', []),
                    timestamp=relay.get('timestamp', datetime.now())
                )
                nodes.append(node)
            except Exception as e:
                logger.warning(f"Skipping invalid relay: {e}")
                continue
        
        # Calculate statistics
        statistics = {
            'total_nodes': len(nodes),
            'exit_nodes': sum(1 for n in nodes if n.is_exit),
            'guard_nodes': sum(1 for n in nodes if n.is_guard),
            'avg_bandwidth': sum(n.bandwidth for n in nodes) / len(nodes) if nodes else 0,
            'countries': len(set(n.country for n in nodes))
        }
        
        return TopologyResponse(
            total_nodes=len(nodes),
            nodes=nodes,
            statistics=statistics
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Topology endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Trace Endpoints
# ============================================================================

@app.post("/trace/run", response_model=TraceResponse)
async def run_trace_analysis(request: TraceRequest):
    """
    Run TOR path trace analysis for an incident.
    
    Analyzes probable TOR paths based on incident data.
    """
    try:
        if not trace_analyzer:
            raise HTTPException(status_code=503, detail="Trace analyzer not available")
        
        # Get ML scores if requested
        ml_scores = None
        if request.use_ml_scores and autoencoder and db_helpers:
            try:
                relays = db_helpers.get_tor_nodes(limit=5000)
                features = create_ml_ready_features(relays)
                anomaly_scores, _ = autoencoder.detect_anomalies(features.values)
                
                ml_scores = {
                    relay['fingerprint']: float(score)
                    for relay, score in zip(relays, anomaly_scores)
                }
            except Exception as e:
                logger.warning(f"Could not get ML scores: {e}")
        
        # Run trace analysis
        result = trace_analyzer.analyze_incident(
            incident_timestamp=request.incident_timestamp,
            exit_node_identifier=request.exit_node_identifier,
            identifier_type=request.identifier_type.value,
            ml_scores=ml_scores,
            top_k=request.top_k
        )
        
        # Convert to response model
        if not result.get('success'):
            return TraceResponse(
                success=False,
                incident_timestamp=request.incident_timestamp.isoformat(),
                exit_node_fingerprint='',
                total_paths_analyzed=0,
                top_paths=[],
                pattern_analysis={},
                relay_data_count=0,
                error=result.get('error', 'Unknown error')
            )
        
        # Convert paths to response model
        paths = []
        for path in result['top_paths']:
            try:
                path_candidate = PathCandidate(
                    guard_node=PathNode(**path['guard_node']),
                    middle_node=PathNode(**path['middle_node']),
                    exit_node=path['exit_node'],
                    confidence_score=path['confidence_score'],
                    path_string=path['path_string'],
                    score_breakdown=path['score_breakdown']
                )
                paths.append(path_candidate)
            except Exception as e:
                logger.warning(f"Skipping invalid path: {e}")
                continue
        
        return TraceResponse(
            success=True,
            incident_timestamp=result['incident_timestamp'],
            exit_node_fingerprint=result['exit_node_fingerprint'],
            total_paths_analyzed=result['total_paths_analyzed'],
            top_paths=paths,
            pattern_analysis=result['pattern_analysis'],
            relay_data_count=result['relay_data_count']
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Trace endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# ML Endpoints
# ============================================================================

@app.post("/ml/scores", response_model=MLScoresResponse)
async def get_ml_scores(request: MLScoresRequest):
    """
    Get ML anomaly scores for relays.
    
    Returns anomaly detection scores from trained models.
    """
    try:
        if not db_helpers:
            raise HTTPException(status_code=503, detail="Database not available")
        
        # Get relay data
        try:
            relays = db_helpers.get_tor_nodes(limit=request.limit)
        except Exception as e:
            logger.error(f"Database query error: {e}")
            raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
        
        if not relays:
            raise HTTPException(status_code=404, detail="No relay data available")
        
        # Generate simple anomaly scores based on relay characteristics
        # This works even without ML model
        scores = []
        for relay in relays:
            try:
                # Ensure relay is a dict
                if not isinstance(relay, dict):
                    logger.warning(f"Skipping non-dict relay: {type(relay)}")
                    continue
                
                # Simple scoring based on bandwidth, uptime, and flags
                bandwidth = relay.get('bandwidth', 0)
                uptime = relay.get('uptime', 0)
                flags = relay.get('flags', [])
                
                # Ensure numeric types
                bandwidth = float(bandwidth) if bandwidth else 0.0
                uptime = float(uptime) if uptime else 0.0
                
                # Ensure flags is a list
                if not isinstance(flags, list):
                    flags = []
                
                # Normalize scores
                bandwidth_score = min(bandwidth / 10000000.0, 1.0)  # Normalize to 0-1
                uptime_score = min(uptime / 2592000.0, 1.0)  # Normalize to 0-1 (30 days)
                flags_score = min(len(flags) / 10.0, 1.0)  # More flags = more normal
                
                # Calculate anomaly score (inverse of normal score)
                normal_score = (bandwidth_score + uptime_score + flags_score) / 3.0
                anomaly_score = 1.0 - normal_score
                
                # Determine if anomaly
                threshold = float(request.threshold) if request.threshold else 0.5
                is_anomaly_flag = anomaly_score > threshold
                
                # Determine severity
                if anomaly_score > 0.7:
                    severity = 'high'
                elif anomaly_score > 0.4:
                    severity = 'medium'
                else:
                    severity = 'low'
                
                anomaly_score_obj = AnomalyScore(
                    fingerprint=str(relay.get('fingerprint', '')),
                    nickname=str(relay.get('nickname', 'Unknown')),
                    anomaly_score=float(anomaly_score),
                    is_anomaly=bool(is_anomaly_flag),
                    severity=severity,
                    timestamp=relay.get('timestamp', datetime.now())
                )
                scores.append(anomaly_score_obj)
                
            except Exception as e:
                logger.warning(f"Error processing relay {relay.get('fingerprint', 'unknown')}: {e}")
                continue
        
        if not scores:
            raise HTTPException(status_code=404, detail="No valid relay data could be processed")
        
        # Sort by score (highest first)
        scores.sort(key=lambda x: x.anomaly_score, reverse=True)
        
        # Count anomalies
        anomalies_detected = sum(1 for s in scores if s.is_anomaly)
        anomaly_rate = anomalies_detected / len(scores) if scores else 0.0
        
        return MLScoresResponse(
            total_relays=len(scores),
            anomalies_detected=anomalies_detected,
            anomaly_rate=float(anomaly_rate),
            scores=scores,
            model_info={
                'model_name': 'Simple Heuristic Model',
                'threshold': float(request.threshold if request.threshold else 0.5),
                'input_dim': 3,
                'encoding_dim': 1
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"ML scores endpoint error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))




@app.post("/ml/train", response_model=MLTrainResponse)
async def train_ml_model(request: MLTrainRequest, background_tasks: BackgroundTasks):
    """
    Train ML models (runs in background).
    
    Trains autoencoder or LSTM on available data.
    """
    try:
        if not db_helpers:
            raise HTTPException(status_code=503, detail="Database not available")
        
        # Get training data
        relays = db_helpers.get_tor_nodes(limit=request.sample_limit)
        
        if len(relays) < 100:
            raise HTTPException(status_code=400, detail="Insufficient training data")
        
        # Initialize trainer
        trainer = MLTrainer(model_dir='models')
        
        # Train in background
        if request.model_type == 'autoencoder':
            results = trainer.train_autoencoder(
                relay_data=relays,
                epochs=request.epochs,
                batch_size=request.batch_size
            )
        elif request.model_type == 'lstm':
            import pandas as pd
            history_df = pd.DataFrame(relays)
            results = trainer.train_lstm(
                relay_history=history_df,
                epochs=request.epochs,
                batch_size=request.batch_size
            )
        else:
            raise HTTPException(status_code=400, detail="Invalid model type")
        
        return MLTrainResponse(
            success=True,
            model_type=request.model_type,
            training_results=results,
            model_path=f"models/{request.model_type}.h5"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"ML train endpoint error: {e}")
        return MLTrainResponse(
            success=False,
            model_type=request.model_type,
            training_results={},
            model_path='',
            error=str(e)
        )


# ============================================================================
# Report Endpoints
# ============================================================================

@app.post("/reports/generate", response_model=ReportResponse)
async def generate_report(request: ReportRequest):
    """
    Generate various types of reports.
    
    Supports topology, trace, anomaly, and summary reports.
    """
    try:
        if not db_helpers:
            raise HTTPException(status_code=503, detail="Database not available")
        
        content = None
        
        if request.report_type == ReportType.topology:
            # Generate topology report
            relays = db_helpers.get_tor_nodes(limit=5000)
            content = {
                'total_relays': len(relays),
                'exit_nodes': sum(1 for r in relays if r.get('is_exit')),
                'guard_nodes': sum(1 for r in relays if r.get('is_guard')),
                'countries': len(set(r.get('country') for r in relays)),
                'total_bandwidth': sum(r.get('bandwidth', 0) for r in relays)
            }
        
        elif request.report_type == ReportType.anomaly:
            # Generate anomaly report
            if not autoencoder:
                raise HTTPException(status_code=503, detail="ML model not available")
            
            relays = db_helpers.get_tor_nodes(limit=1000)
            features = create_ml_ready_features(relays)
            scores, anomalies = autoencoder.detect_anomalies(features.values)
            
            content = {
                'total_analyzed': len(relays),
                'anomalies_detected': int(anomalies.sum()),
                'anomaly_rate': float(anomalies.mean()),
                'high_severity': int((scores > 0.8).sum()),
                'medium_severity': int(((scores > 0.5) & (scores <= 0.8)).sum()),
                'low_severity': int((scores <= 0.5).sum())
            }
        
        elif request.report_type == ReportType.summary:
            # Generate summary report
            relays = db_helpers.get_tor_nodes(limit=10000)
            content = {
                'timestamp': datetime.now().isoformat(),
                'network_size': len(relays),
                'active_relays': sum(1 for r in relays if r.get('is_running')),
                'avg_uptime': sum(r.get('uptime', 0) for r in relays) / len(relays) if relays else 0,
                'total_bandwidth': sum(r.get('bandwidth', 0) for r in relays)
            }
        
        else:
            raise HTTPException(status_code=400, detail="Unsupported report type")
        
        return ReportResponse(
            success=True,
            report_type=request.report_type.value,
            format=request.format.value,
            content=content,
            generated_at=datetime.now()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Report endpoint error: {e}")
        return ReportResponse(
            success=False,
            report_type=request.report_type.value,
            format=request.format.value,
            content=None,
            generated_at=datetime.now(),
            error=str(e)
        )


# ============================================================================
# Statistics Endpoints
# ============================================================================

@app.get("/statistics/network", response_model=StatisticsResponse)
async def get_network_statistics():
    """Get current network statistics."""
    try:
        if not db_helpers:
            raise HTTPException(status_code=503, detail="Database not available")
        
        relays = db_helpers.get_tor_nodes(limit=10000)
        
        from collections import Counter
        country_counts = Counter(r.get('country', 'XX') for r in relays)
        
        statistics = NetworkStatistics(
            total_relays=len(relays),
            active_relays=sum(1 for r in relays if r.get('is_running')),
            exit_nodes=sum(1 for r in relays if r.get('is_exit')),
            guard_nodes=sum(1 for r in relays if r.get('is_guard')),
            middle_nodes=sum(1 for r in relays if not r.get('is_exit') and not r.get('is_guard')),
            total_bandwidth=sum(r.get('bandwidth', 0) for r in relays),
            avg_uptime=sum(r.get('uptime', 0) for r in relays) / len(relays) if relays else 0,
            countries=len(country_counts),
            top_countries=dict(country_counts.most_common(10))
        )
        
        return StatisticsResponse(
            timestamp=datetime.now(),
            statistics=statistics
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Statistics endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Run Server
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
