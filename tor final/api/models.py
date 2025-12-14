"""
KANDARI - API Models
Pydantic models for request/response validation
"""

from pydantic import BaseModel, Field, validator
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum


class IdentifierType(str, Enum):
    """Type of node identifier."""
    fingerprint = "fingerprint"
    ip = "ip"
    nickname = "nickname"


class ConfidenceLevel(str, Enum):
    """Confidence level categories."""
    high = "high"
    medium = "medium"
    low = "low"


# ============================================================================
# Topology Endpoints
# ============================================================================

class TopologyRequest(BaseModel):
    """Request for topology data."""
    limit: int = Field(default=1000, ge=1, le=10000, description="Maximum number of nodes")
    role_filter: Optional[str] = Field(default=None, description="Filter by role: Exit, Guard, Middle")
    country_filter: Optional[str] = Field(default=None, description="Filter by country code")
    min_bandwidth: Optional[int] = Field(default=None, description="Minimum bandwidth in bytes/s")


class RelayNode(BaseModel):
    """TOR relay node information."""
    fingerprint: str
    nickname: str
    address: str
    or_port: int
    role: str
    is_exit: bool
    is_guard: bool
    bandwidth: int
    uptime: int
    country: str
    flags: List[str]
    timestamp: datetime


class TopologyResponse(BaseModel):
    """Response with topology data."""
    total_nodes: int
    nodes: List[RelayNode]
    statistics: Dict[str, Any]


# ============================================================================
# Trace Endpoints
# ============================================================================

class TraceRequest(BaseModel):
    """Request for path trace analysis."""
    incident_timestamp: datetime = Field(..., description="When the incident occurred")
    exit_node_identifier: str = Field(..., description="Exit node fingerprint, IP, or nickname")
    identifier_type: IdentifierType = Field(default=IdentifierType.fingerprint)
    top_k: int = Field(default=20, ge=1, le=100, description="Number of top paths to return")
    use_ml_scores: bool = Field(default=True, description="Include ML anomaly scores")


class PathNode(BaseModel):
    """Node in a TOR path."""
    fingerprint: str
    nickname: str
    address: str
    country: str
    bandwidth: int
    uptime: int


class PathCandidate(BaseModel):
    """Candidate TOR path."""
    guard_node: PathNode
    middle_node: PathNode
    exit_node: Dict[str, str]
    confidence_score: float
    path_string: str
    score_breakdown: Dict[str, float]


class TraceResponse(BaseModel):
    """Response with trace analysis results."""
    success: bool
    incident_timestamp: str
    exit_node_fingerprint: str
    total_paths_analyzed: int
    top_paths: List[PathCandidate]
    pattern_analysis: Dict[str, Any]
    relay_data_count: int
    error: Optional[str] = None


# ============================================================================
# ML Endpoints
# ============================================================================

class MLScoresRequest(BaseModel):
    """Request for ML anomaly scores."""
    limit: int = Field(default=1000, ge=1, le=10000)
    threshold: Optional[float] = Field(default=None, ge=0.0, le=1.0, description="Anomaly threshold")
    model_name: str = Field(default="autoencoder", description="Model to use")


class AnomalyScore(BaseModel):
    """Anomaly score for a relay."""
    fingerprint: str
    nickname: str
    anomaly_score: float
    is_anomaly: bool
    severity: str
    timestamp: datetime


class MLScoresResponse(BaseModel):
    """Response with ML anomaly scores."""
    total_relays: int
    anomalies_detected: int
    anomaly_rate: float
    scores: List[AnomalyScore]
    model_info: Dict[str, Any]


class MLTrainRequest(BaseModel):
    """Request to train ML models."""
    model_type: str = Field(..., description="autoencoder or lstm")
    epochs: int = Field(default=50, ge=1, le=200)
    batch_size: int = Field(default=128, ge=16, le=512)
    sample_limit: int = Field(default=10000, ge=100, le=100000)


class MLTrainResponse(BaseModel):
    """Response from ML training."""
    success: bool
    model_type: str
    training_results: Dict[str, Any]
    model_path: str
    error: Optional[str] = None


# ============================================================================
# Report Endpoints
# ============================================================================

class ReportType(str, Enum):
    """Type of report to generate."""
    topology = "topology"
    trace = "trace"
    anomaly = "anomaly"
    summary = "summary"


class ReportFormat(str, Enum):
    """Report output format."""
    json = "json"
    markdown = "markdown"
    pdf = "pdf"


class ReportRequest(BaseModel):
    """Request to generate a report."""
    report_type: ReportType
    format: ReportFormat = Field(default=ReportFormat.json)
    include_visualizations: bool = Field(default=False)
    filters: Optional[Dict[str, Any]] = Field(default=None)


class ReportResponse(BaseModel):
    """Response with generated report."""
    success: bool
    report_type: str
    format: str
    content: Any
    generated_at: datetime
    error: Optional[str] = None


# ============================================================================
# Statistics Endpoints
# ============================================================================

class NetworkStatistics(BaseModel):
    """Network-level statistics."""
    total_relays: int
    active_relays: int
    exit_nodes: int
    guard_nodes: int
    middle_nodes: int
    total_bandwidth: int
    avg_uptime: float
    countries: int
    top_countries: Dict[str, int]


class StatisticsResponse(BaseModel):
    """Response with network statistics."""
    timestamp: datetime
    statistics: NetworkStatistics


# ============================================================================
# Health Check
# ============================================================================

class HealthResponse(BaseModel):
    """API health check response."""
    status: str
    version: str
    timestamp: datetime
    services: Dict[str, bool]
