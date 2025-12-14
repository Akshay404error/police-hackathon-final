"""
KANDARI - Correlation Module

TOR path correlation and trace analysis.

IMPORTANT ETHICAL NOTICE:
This module analyzes NETWORK PATHS for security monitoring.
It does NOT and CANNOT deanonymize TOR users.
All analysis is for network health and incident investigation only.
"""

from .path_correlator import TORPathCorrelator
from .trace_analyzer import TORTraceAnalyzer

__all__ = [
    'TORPathCorrelator',
    'TORTraceAnalyzer'
]
