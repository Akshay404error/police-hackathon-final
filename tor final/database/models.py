"""
KANDARI - Database Models
Data models and schemas for MongoDB collections
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
from dataclasses import dataclass, field, asdict


@dataclass
class RelayModel:
    """
    Data model for TOR relay information.
    
    Combines consensus and descriptor data.
    """
    
    # Identification
    fingerprint: str
    nickname: str
    address: str
    or_port: int
    dir_port: Optional[int] = None
    
    # Role and capabilities
    role: str = 'Unknown'
    flags: List[str] = field(default_factory=list)
    is_exit: bool = False
    is_guard: bool = False
    is_stable: bool = False
    is_fast: bool = False
    is_running: bool = False
    is_valid: bool = False
    
    # Geographic information
    country: Optional[str] = None
    country_code: Optional[str] = None
    
    # Bandwidth
    bandwidth: Optional[int] = None
    bandwidth_rate: Optional[int] = None
    bandwidth_burst: Optional[int] = None
    observed_bandwidth: Optional[int] = None
    measured: Optional[int] = None
    consensus_weight: Optional[int] = None
    
    # Platform
    platform: Optional[str] = None
    tor_version: Optional[str] = None
    operating_system: Optional[str] = None
    
    # Contact and policy
    contact: Optional[str] = None
    exit_policy: Optional[str] = None
    exit_policy_summary: Optional[str] = None
    
    # Timing
    published: Optional[datetime] = None
    uptime: Optional[int] = None
    uptime_percentage: Optional[float] = None
    
    # Family
    family: List[str] = field(default_factory=list)
    family_size: int = 0
    
    # Metadata
    hibernating: bool = False
    allow_single_hop_exits: bool = False
    version: Optional[str] = None
    
    # Timestamps
    collected_at: datetime = field(default_factory=datetime.now)
    parsed_at: Optional[datetime] = None
    fetched_at: Optional[datetime] = None
    
    # Source tracking
    source: str = 'consensus'
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RelayModel':
        """Create model from dictionary."""
        return cls(**{k: v for k, v in data.items() if k in cls.__annotations__})


@dataclass
class AnomalyModel:
    """Data model for anomaly detection results."""
    
    relay_fingerprint: str
    anomaly_type: str
    severity: str  # 'low', 'medium', 'high', 'critical'
    confidence: float
    score: float
    
    # Details
    description: Optional[str] = None
    features: Dict[str, Any] = field(default_factory=dict)
    
    # Status
    status: str = 'detected'  # 'detected', 'investigating', 'resolved', 'false_positive'
    
    # Timestamps
    detected_at: datetime = field(default_factory=datetime.now)
    resolved_at: Optional[datetime] = None
    
    # Model info
    model_name: str = 'unknown'
    model_version: str = '1.0.0'
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary."""
        return asdict(self)


@dataclass
class AnalysisModel:
    """Data model for correlation analysis results."""
    
    analysis_type: str
    relay_fingerprints: List[str]
    
    # Results
    correlation_score: float
    pattern_type: Optional[str] = None
    findings: Dict[str, Any] = field(default_factory=dict)
    
    # Timestamps
    analyzed_at: datetime = field(default_factory=datetime.now)
    
    # Metadata
    analyst: str = 'system'
    notes: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary."""
        return asdict(self)
