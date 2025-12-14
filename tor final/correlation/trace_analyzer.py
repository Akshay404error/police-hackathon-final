"""
KANDARI - TOR Trace Analyzer
High-level interface for TOR path tracing and incident analysis
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import logging

from .path_correlator import TORPathCorrelator
from database.helpers import MongoDBHelpers

logger = logging.getLogger(__name__)


class TORTraceAnalyzer:
    """
    Analyze TOR network traces for incident investigation.
    
    Provides high-level interface for:
    - Incident-based path correlation
    - Historical pattern analysis
    - Confidence-based ranking
    - Report generation
    
    IMPORTANT: This tool analyzes NETWORK PATTERNS for security monitoring.
    It does NOT and CANNOT deanonymize TOR users.
    """
    
    def __init__(
        self,
        time_window_minutes: int = 60,
        use_database: bool = True
    ):
        """
        Initialize trace analyzer.
        
        Args:
            time_window_minutes: Time window for correlation
            use_database: Whether to use MongoDB for data
        """
        self.correlator = TORPathCorrelator(time_window_minutes=time_window_minutes)
        self.db_helpers = None
        
        if use_database:
            try:
                self.db_helpers = MongoDBHelpers()
                logger.info("Connected to MongoDB for trace analysis")
            except Exception as e:
                logger.warning(f"Could not connect to MongoDB: {e}")
        
        logger.info("TOR Trace Analyzer initialized")
    
    def analyze_incident(
        self,
        incident_timestamp: datetime,
        exit_node_identifier: str,
        identifier_type: str = 'fingerprint',
        ml_scores: Optional[Dict[str, float]] = None,
        top_k: int = 20
    ) -> Dict[str, Any]:
        """
        Analyze an incident and rank probable TOR paths.
        
        Args:
            incident_timestamp: When the incident occurred
            exit_node_identifier: Exit node fingerprint, IP, or nickname
            identifier_type: Type of identifier ('fingerprint', 'ip', 'nickname')
            ml_scores: Optional ML anomaly scores
            top_k: Number of top paths to return
            
        Returns:
            Analysis results with ranked paths
        """
        logger.info("=" * 80)
        logger.info("INCIDENT ANALYSIS")
        logger.info("=" * 80)
        logger.info(f"Timestamp: {incident_timestamp}")
        logger.info(f"Exit Node ({identifier_type}): {exit_node_identifier}")
        logger.info("=" * 80)
        
        # Get relay data
        relay_data = self._get_relay_data(incident_timestamp)
        
        if not relay_data:
            logger.error("No relay data available for analysis")
            return {
                'success': False,
                'error': 'No relay data available',
                'paths': []
            }
        
        # Find exit node fingerprint
        exit_fingerprint = self._resolve_exit_node(
            exit_node_identifier,
            identifier_type,
            relay_data
        )
        
        if not exit_fingerprint:
            logger.error(f"Could not resolve exit node: {exit_node_identifier}")
            return {
                'success': False,
                'error': f'Exit node not found: {exit_node_identifier}',
                'paths': []
            }
        
        # Correlate paths
        paths = self.correlator.correlate_path(
            incident_timestamp=incident_timestamp,
            exit_node_fingerprint=exit_fingerprint,
            relay_data=relay_data,
            ml_scores=ml_scores,
            top_k=top_k
        )
        
        # Analyze patterns
        pattern_analysis = self.correlator.analyze_path_patterns(paths)
        
        # Create result
        result = {
            'success': True,
            'incident_timestamp': incident_timestamp.isoformat(),
            'exit_node_fingerprint': exit_fingerprint,
            'total_paths_analyzed': len(paths),
            'top_paths': paths[:top_k],
            'pattern_analysis': pattern_analysis,
            'relay_data_count': len(relay_data)
        }
        
        logger.info(f"\nAnalysis complete: {len(paths)} paths ranked")
        logger.info(f"Top path confidence: {paths[0]['confidence_score']:.4f}" if paths else "No paths found")
        
        return result
    
    def batch_analyze_incidents(
        self,
        incidents: List[Dict[str, Any]],
        ml_scores: Optional[Dict[str, float]] = None
    ) -> List[Dict[str, Any]]:
        """
        Analyze multiple incidents in batch.
        
        Args:
            incidents: List of incident dictionaries with 'timestamp' and 'exit_node'
            ml_scores: Optional ML anomaly scores
            
        Returns:
            List of analysis results
        """
        logger.info(f"Batch analyzing {len(incidents)} incidents")
        
        results = []
        for i, incident in enumerate(incidents):
            logger.info(f"\nProcessing incident {i+1}/{len(incidents)}")
            
            timestamp = incident.get('timestamp')
            exit_node = incident.get('exit_node')
            
            if not timestamp or not exit_node:
                logger.warning(f"Skipping incident {i+1}: missing data")
                continue
            
            # Convert timestamp if needed
            if isinstance(timestamp, str):
                timestamp = pd.to_datetime(timestamp)
            
            result = self.analyze_incident(
                incident_timestamp=timestamp,
                exit_node_identifier=exit_node,
                ml_scores=ml_scores,
                top_k=10
            )
            
            results.append(result)
        
        logger.info(f"\nBatch analysis complete: {len(results)} incidents processed")
        
        return results
    
    def generate_trace_report(
        self,
        analysis_result: Dict[str, Any],
        output_format: str = 'dict'
    ) -> Any:
        """
        Generate a trace report from analysis results.
        
        Args:
            analysis_result: Result from analyze_incident()
            output_format: 'dict', 'dataframe', or 'markdown'
            
        Returns:
            Report in specified format
        """
        if not analysis_result.get('success'):
            return None
        
        if output_format == 'dataframe':
            return self.correlator.export_paths_to_dataframe(
                analysis_result['top_paths']
            )
        
        elif output_format == 'markdown':
            return self._generate_markdown_report(analysis_result)
        
        else:
            return analysis_result
    
    def _get_relay_data(self, timestamp: datetime) -> List[Dict[str, Any]]:
        """
        Get relay data for analysis.
        
        Args:
            timestamp: Incident timestamp
            
        Returns:
            List of relay data
        """
        if self.db_helpers:
            try:
                # Get relays from database
                time_start = timestamp - timedelta(hours=1)
                time_end = timestamp + timedelta(hours=1)
                
                relays = self.db_helpers.get_tor_nodes(
                    filters={
                        'timestamp': {
                            '$gte': time_start,
                            '$lte': time_end
                        }
                    },
                    limit=10000
                )
                
                logger.info(f"Retrieved {len(relays)} relays from database")
                return relays
                
            except Exception as e:
                logger.warning(f"Could not retrieve from database: {e}")
        
        # Return empty if no database
        logger.warning("No relay data available (database not connected)")
        return []
    
    def _resolve_exit_node(
        self,
        identifier: str,
        identifier_type: str,
        relay_data: List[Dict[str, Any]]
    ) -> Optional[str]:
        """
        Resolve exit node identifier to fingerprint.
        
        Args:
            identifier: Node identifier
            identifier_type: Type of identifier
            relay_data: Available relay data
            
        Returns:
            Fingerprint or None
        """
        if identifier_type == 'fingerprint':
            return identifier
        
        # Search in relay data
        for relay in relay_data:
            if identifier_type == 'ip' and relay.get('address') == identifier:
                return relay.get('fingerprint')
            elif identifier_type == 'nickname' and relay.get('nickname') == identifier:
                return relay.get('fingerprint')
        
        return None
    
    def _generate_markdown_report(self, analysis_result: Dict[str, Any]) -> str:
        """Generate markdown report from analysis results."""
        md = []
        
        md.append("# TOR Path Trace Analysis Report\n")
        md.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        md.append("---\n")
        
        md.append("## Incident Details\n")
        md.append(f"- **Timestamp:** {analysis_result['incident_timestamp']}")
        md.append(f"- **Exit Node:** `{analysis_result['exit_node_fingerprint']}`")
        md.append(f"- **Relay Data:** {analysis_result['relay_data_count']} nodes analyzed")
        md.append(f"- **Paths Found:** {analysis_result['total_paths_analyzed']}\n")
        
        md.append("## Pattern Analysis\n")
        pattern = analysis_result.get('pattern_analysis', {})
        md.append(f"- **Average Confidence:** {pattern.get('avg_confidence_score', 0):.4f}")
        md.append(f"- **High Confidence Paths:** {pattern.get('high_confidence_paths', 0)}")
        md.append(f"- **Medium Confidence Paths:** {pattern.get('medium_confidence_paths', 0)}")
        md.append(f"- **Low Confidence Paths:** {pattern.get('low_confidence_paths', 0)}\n")
        
        md.append("## Top Ranked Paths\n")
        for i, path in enumerate(analysis_result['top_paths'][:10], 1):
            md.append(f"### Path #{i} (Confidence: {path['confidence_score']:.4f})\n")
            md.append(f"**Route:** {path['path_string']}\n")
            
            md.append("**Guard Node:**")
            md.append(f"- Fingerprint: `{path['guard_node']['fingerprint'][:16]}...`")
            md.append(f"- Nickname: {path['guard_node']['nickname']}")
            md.append(f"- Country: {path['guard_node']['country']}")
            md.append(f"- Bandwidth: {path['guard_node']['bandwidth']:,} bytes/s\n")
            
            md.append("**Middle Node:**")
            md.append(f"- Fingerprint: `{path['middle_node']['fingerprint'][:16]}...`")
            md.append(f"- Nickname: {path['middle_node']['nickname']}")
            md.append(f"- Country: {path['middle_node']['country']}")
            md.append(f"- Bandwidth: {path['middle_node']['bandwidth']:,} bytes/s\n")
            
            md.append("**Score Breakdown:**")
            breakdown = path['score_breakdown']
            md.append(f"- Stability: {breakdown['stability_score']:.4f}")
            md.append(f"- Bandwidth: {breakdown['bandwidth_score']:.4f}")
            md.append(f"- Geographic Diversity: {breakdown['geographic_diversity']:.4f}")
            md.append(f"- Flag Quality: {breakdown['flag_quality']:.4f}")
            md.append(f"- ML Confidence: {breakdown['ml_confidence']:.4f}\n")
        
        md.append("---\n")
        md.append("*This analysis is for network security monitoring only.*\n")
        md.append("*It does not and cannot deanonymize TOR users.*\n")
        
        return '\n'.join(md)
