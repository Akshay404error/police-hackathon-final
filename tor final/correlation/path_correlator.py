"""
KANDARI - TOR Path Correlation Engine
Analyze and rank probable TOR paths based on incident data
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import logging
import networkx as nx

logger = logging.getLogger(__name__)


class TORPathCorrelator:
    """
    Correlate TOR network paths based on incident data.
    
    Analyzes:
    - Time-based alignment
    - TOR path selection rules
    - Node stability metrics
    - ML confidence scores
    
    IMPORTANT: This analyzes NETWORK PATHS, not user identities.
    It cannot and does not attempt to deanonymize TOR users.
    """
    
    def __init__(self, time_window_minutes: int = 60):
        """
        Initialize path correlator.
        
        Args:
            time_window_minutes: Time window for correlation
        """
        self.time_window = timedelta(minutes=time_window_minutes)
        self.graph = nx.DiGraph()
        
        logger.info(f"TOR Path Correlator initialized (time_window={time_window_minutes}min)")
    
    def build_network_graph(self, relay_data: List[Dict[str, Any]]):
        """
        Build TOR network graph from relay data.
        
        Args:
            relay_data: List of relay dictionaries
        """
        logger.info(f"Building network graph from {len(relay_data)} relays")
        
        # Clear existing graph
        self.graph.clear()
        
        # Add nodes
        for relay in relay_data:
            fingerprint = relay.get('fingerprint')
            if not fingerprint:
                continue
            
            # Add node with attributes
            self.graph.add_node(
                fingerprint,
                nickname=relay.get('nickname', 'Unknown'),
                address=relay.get('address', ''),
                role=relay.get('role', 'Unknown'),
                is_exit=relay.get('is_exit', False),
                is_guard=relay.get('is_guard', False),
                bandwidth=relay.get('bandwidth', 0),
                uptime=relay.get('uptime', 0),
                country=relay.get('country', 'XX'),
                flags=relay.get('flags', []),
                timestamp=relay.get('timestamp', datetime.now())
            )
        
        logger.info(f"Network graph built: {self.graph.number_of_nodes()} nodes")
    
    def correlate_path(
        self,
        incident_timestamp: datetime,
        exit_node_fingerprint: str,
        relay_data: List[Dict[str, Any]],
        ml_scores: Optional[Dict[str, float]] = None,
        top_k: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Correlate and rank probable TOR paths for an incident.
        
        Args:
            incident_timestamp: When the incident occurred
            exit_node_fingerprint: Known exit node fingerprint
            relay_data: Available relay data
            ml_scores: Optional ML anomaly scores per relay
            top_k: Number of top paths to return
            
        Returns:
            List of ranked path candidates with confidence scores
        """
        logger.info(f"Correlating path for incident at {incident_timestamp}")
        logger.info(f"Exit node: {exit_node_fingerprint}")
        
        # Build network graph
        self.build_network_graph(relay_data)
        
        # Verify exit node exists
        if exit_node_fingerprint not in self.graph:
            logger.warning(f"Exit node {exit_node_fingerprint} not found in graph")
            return []
        
        # Get candidate relays active during time window
        candidates = self._get_active_relays(incident_timestamp, relay_data)
        logger.info(f"Found {len(candidates)} active relays in time window")
        
        # Separate by role
        guard_candidates = [r for r in candidates if r.get('is_guard', False)]
        middle_candidates = [r for r in candidates if not r.get('is_exit', False) and not r.get('is_guard', False)]
        
        logger.info(f"Guard candidates: {len(guard_candidates)}")
        logger.info(f"Middle candidates: {len(middle_candidates)}")
        
        # Generate and rank paths
        paths = self._generate_paths(
            exit_node_fingerprint,
            guard_candidates,
            middle_candidates,
            ml_scores
        )
        
        # Sort by confidence score
        paths.sort(key=lambda x: x['confidence_score'], reverse=True)
        
        # Return top K
        top_paths = paths[:top_k]
        
        logger.info(f"Returning top {len(top_paths)} paths")
        
        return top_paths
    
    def _get_active_relays(
        self,
        timestamp: datetime,
        relay_data: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Get relays active during time window.
        
        Args:
            timestamp: Incident timestamp
            relay_data: All relay data
            
        Returns:
            List of active relays
        """
        active = []
        
        for relay in relay_data:
            relay_time = relay.get('timestamp')
            if not relay_time:
                continue
            
            # Convert to datetime if needed
            if isinstance(relay_time, str):
                try:
                    relay_time = pd.to_datetime(relay_time)
                except:
                    continue
            
            # Check if within time window
            time_diff = abs(timestamp - relay_time)
            if time_diff <= self.time_window:
                active.append(relay)
        
        return active
    
    def _generate_paths(
        self,
        exit_fingerprint: str,
        guard_candidates: List[Dict[str, Any]],
        middle_candidates: List[Dict[str, Any]],
        ml_scores: Optional[Dict[str, float]] = None
    ) -> List[Dict[str, Any]]:
        """
        Generate and score possible TOR paths.
        
        Args:
            exit_fingerprint: Exit node fingerprint
            guard_candidates: Candidate guard nodes
            middle_candidates: Candidate middle nodes
            ml_scores: ML anomaly scores
            
        Returns:
            List of path candidates with scores
        """
        paths = []
        
        # TOR path: Guard -> Middle -> Exit
        for guard in guard_candidates:
            guard_fp = guard.get('fingerprint')
            if not guard_fp:
                continue
            
            for middle in middle_candidates:
                middle_fp = middle.get('fingerprint')
                if not middle_fp:
                    continue
                
                # Skip if same node
                if guard_fp == middle_fp or guard_fp == exit_fingerprint or middle_fp == exit_fingerprint:
                    continue
                
                # Calculate path score
                score_components = self._calculate_path_score(
                    guard, middle, exit_fingerprint, ml_scores
                )
                
                path = {
                    'guard_node': {
                        'fingerprint': guard_fp,
                        'nickname': guard.get('nickname', 'Unknown'),
                        'address': guard.get('address', ''),
                        'country': guard.get('country', 'XX'),
                        'bandwidth': guard.get('bandwidth', 0),
                        'uptime': guard.get('uptime', 0)
                    },
                    'middle_node': {
                        'fingerprint': middle_fp,
                        'nickname': middle.get('nickname', 'Unknown'),
                        'address': middle.get('address', ''),
                        'country': middle.get('country', 'XX'),
                        'bandwidth': middle.get('bandwidth', 0),
                        'uptime': middle.get('uptime', 0)
                    },
                    'exit_node': {
                        'fingerprint': exit_fingerprint
                    },
                    'confidence_score': score_components['total_score'],
                    'score_breakdown': score_components,
                    'path_string': f"{guard_fp[:8]}...→{middle_fp[:8]}...→{exit_fingerprint[:8]}..."
                }
                
                paths.append(path)
        
        return paths
    
    def _calculate_path_score(
        self,
        guard: Dict[str, Any],
        middle: Dict[str, Any],
        exit_fingerprint: str,
        ml_scores: Optional[Dict[str, float]] = None
    ) -> Dict[str, float]:
        """
        Calculate confidence score for a path.
        
        Scoring factors:
        - Node stability (uptime)
        - Bandwidth capacity
        - Geographic diversity
        - Flag quality
        - ML confidence (if available)
        
        Args:
            guard: Guard node data
            middle: Middle node data
            exit_fingerprint: Exit node fingerprint
            ml_scores: ML anomaly scores
            
        Returns:
            Dictionary of score components
        """
        scores = {}
        
        # 1. Stability score (0-1)
        guard_uptime = guard.get('uptime', 0)
        middle_uptime = middle.get('uptime', 0)
        
        # Normalize uptime (30 days = 1.0)
        max_uptime = 30 * 24 * 3600
        guard_stability = min(guard_uptime / max_uptime, 1.0)
        middle_stability = min(middle_uptime / max_uptime, 1.0)
        
        scores['stability_score'] = (guard_stability + middle_stability) / 2
        
        # 2. Bandwidth score (0-1)
        guard_bw = guard.get('bandwidth', 0)
        middle_bw = middle.get('bandwidth', 0)
        
        # Normalize bandwidth (100 Mbps = 1.0)
        max_bw = 100 * 1024 * 1024
        guard_bw_score = min(guard_bw / max_bw, 1.0)
        middle_bw_score = min(middle_bw / max_bw, 1.0)
        
        scores['bandwidth_score'] = (guard_bw_score + middle_bw_score) / 2
        
        # 3. Geographic diversity score (0-1)
        guard_country = guard.get('country', 'XX')
        middle_country = middle.get('country', 'XX')
        
        # Prefer different countries (diversity)
        if guard_country != middle_country:
            scores['geographic_diversity'] = 1.0
        else:
            scores['geographic_diversity'] = 0.5
        
        # 4. Flag quality score (0-1)
        guard_flags = guard.get('flags', [])
        middle_flags = middle.get('flags', [])
        
        important_flags = ['Running', 'Stable', 'Fast', 'Valid']
        
        guard_flag_score = sum(1 for flag in important_flags if flag in guard_flags) / len(important_flags)
        middle_flag_score = sum(1 for flag in important_flags if flag in middle_flags) / len(important_flags)
        
        scores['flag_quality'] = (guard_flag_score + middle_flag_score) / 2
        
        # 5. ML confidence score (0-1)
        if ml_scores:
            guard_fp = guard.get('fingerprint')
            middle_fp = middle.get('fingerprint')
            
            # Lower anomaly score = higher confidence
            guard_anomaly = ml_scores.get(guard_fp, 0.5)
            middle_anomaly = ml_scores.get(middle_fp, 0.5)
            
            # Invert anomaly scores (low anomaly = high confidence)
            guard_confidence = 1.0 - min(guard_anomaly, 1.0)
            middle_confidence = 1.0 - min(middle_anomaly, 1.0)
            
            scores['ml_confidence'] = (guard_confidence + middle_confidence) / 2
        else:
            scores['ml_confidence'] = 0.5  # Neutral if no ML scores
        
        # 6. Path selection probability (TOR-like)
        # TOR selects based on bandwidth-weighted probability
        total_bw = guard_bw + middle_bw + 1  # +1 to avoid division by zero
        scores['selection_probability'] = (guard_bw + middle_bw) / total_bw
        
        # Calculate total score (weighted average)
        weights = {
            'stability_score': 0.25,
            'bandwidth_score': 0.20,
            'geographic_diversity': 0.15,
            'flag_quality': 0.15,
            'ml_confidence': 0.15,
            'selection_probability': 0.10
        }
        
        total_score = sum(scores[key] * weights[key] for key in weights.keys())
        scores['total_score'] = total_score
        
        return scores
    
    def analyze_path_patterns(
        self,
        paths: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Analyze patterns in ranked paths.
        
        Args:
            paths: List of ranked paths
            
        Returns:
            Pattern analysis results
        """
        if not paths:
            return {}
        
        # Extract countries
        guard_countries = [p['guard_node']['country'] for p in paths]
        middle_countries = [p['middle_node']['country'] for p in paths]
        
        # Most common countries
        from collections import Counter
        guard_country_counts = Counter(guard_countries)
        middle_country_counts = Counter(middle_countries)
        
        # Average scores
        avg_confidence = np.mean([p['confidence_score'] for p in paths])
        avg_stability = np.mean([p['score_breakdown']['stability_score'] for p in paths])
        avg_bandwidth = np.mean([p['score_breakdown']['bandwidth_score'] for p in paths])
        
        analysis = {
            'total_paths': len(paths),
            'avg_confidence_score': float(avg_confidence),
            'avg_stability_score': float(avg_stability),
            'avg_bandwidth_score': float(avg_bandwidth),
            'top_guard_countries': dict(guard_country_counts.most_common(5)),
            'top_middle_countries': dict(middle_country_counts.most_common(5)),
            'high_confidence_paths': len([p for p in paths if p['confidence_score'] > 0.7]),
            'medium_confidence_paths': len([p for p in paths if 0.4 <= p['confidence_score'] <= 0.7]),
            'low_confidence_paths': len([p for p in paths if p['confidence_score'] < 0.4])
        }
        
        return analysis
    
    def export_paths_to_dataframe(
        self,
        paths: List[Dict[str, Any]]
    ) -> pd.DataFrame:
        """
        Export paths to pandas DataFrame for analysis.
        
        Args:
            paths: List of ranked paths
            
        Returns:
            DataFrame with path data
        """
        if not paths:
            return pd.DataFrame()
        
        rows = []
        for i, path in enumerate(paths):
            row = {
                'rank': i + 1,
                'confidence_score': path['confidence_score'],
                'guard_fingerprint': path['guard_node']['fingerprint'],
                'guard_nickname': path['guard_node']['nickname'],
                'guard_country': path['guard_node']['country'],
                'guard_bandwidth': path['guard_node']['bandwidth'],
                'middle_fingerprint': path['middle_node']['fingerprint'],
                'middle_nickname': path['middle_node']['nickname'],
                'middle_country': path['middle_node']['country'],
                'middle_bandwidth': path['middle_node']['bandwidth'],
                'exit_fingerprint': path['exit_node']['fingerprint'],
                'path_string': path['path_string'],
                'stability_score': path['score_breakdown']['stability_score'],
                'bandwidth_score': path['score_breakdown']['bandwidth_score'],
                'geographic_diversity': path['score_breakdown']['geographic_diversity'],
                'flag_quality': path['score_breakdown']['flag_quality'],
                'ml_confidence': path['score_breakdown']['ml_confidence']
            }
            rows.append(row)
        
        return pd.DataFrame(rows)
    
    def visualize_top_paths(
        self,
        paths: List[Dict[str, Any]],
        top_n: int = 5
    ) -> nx.DiGraph:
        """
        Create a graph visualization of top paths.
        
        Args:
            paths: List of ranked paths
            top_n: Number of top paths to visualize
            
        Returns:
            NetworkX graph for visualization
        """
        viz_graph = nx.DiGraph()
        
        for i, path in enumerate(paths[:top_n]):
            guard_fp = path['guard_node']['fingerprint']
            middle_fp = path['middle_node']['fingerprint']
            exit_fp = path['exit_node']['fingerprint']
            
            # Add nodes
            viz_graph.add_node(guard_fp, role='Guard', **path['guard_node'])
            viz_graph.add_node(middle_fp, role='Middle', **path['middle_node'])
            viz_graph.add_node(exit_fp, role='Exit')
            
            # Add edges with confidence scores
            viz_graph.add_edge(guard_fp, middle_fp, weight=path['confidence_score'], path_rank=i+1)
            viz_graph.add_edge(middle_fp, exit_fp, weight=path['confidence_score'], path_rank=i+1)
        
        return viz_graph
