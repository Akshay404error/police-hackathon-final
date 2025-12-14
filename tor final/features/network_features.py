"""
KANDARI - Network Feature Engineering
Extract network-level features from TOR data
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional
from collections import Counter
import logging

logger = logging.getLogger(__name__)


class NetworkFeatureExtractor:
    """
    Extract network-level features from TOR relay collections.
    
    Features include:
    - Network topology metrics
    - Geographic distribution
    - Role distribution
    - Bandwidth distribution
    - Network health indicators
    """
    
    def __init__(self):
        """Initialize network feature extractor."""
        self.feature_names = []
        logger.info("Network feature extractor initialized")
    
    def extract_network_features(
        self,
        relay_data: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Extract network-level features from relay collection.
        
        Args:
            relay_data: List of relay dictionaries
            
        Returns:
            Dictionary of network features
        """
        if not relay_data:
            logger.warning("No relay data provided")
            return {}
        
        df = pd.DataFrame(relay_data)
        
        features = {}
        
        # Basic network stats
        features.update(self._extract_basic_network_stats(df))
        
        # Geographic distribution
        features.update(self._extract_geographic_distribution(df))
        
        # Role distribution
        features.update(self._extract_role_distribution(df))
        
        # Bandwidth distribution
        features.update(self._extract_bandwidth_distribution(df))
        
        # Network health
        features.update(self._extract_network_health(df))
        
        # Diversity metrics
        features.update(self._extract_diversity_metrics(df))
        
        self.feature_names = list(features.keys())
        
        logger.info(f"Extracted {len(features)} network-level features")
        
        return features
    
    def _extract_basic_network_stats(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Extract basic network statistics."""
        return {
            'total_relays': len(df),
            'unique_ips': df['address'].nunique() if 'address' in df.columns else 0,
            'unique_countries': df['country'].nunique() if 'country' in df.columns else 0,
            'avg_uptime': df['uptime'].mean() if 'uptime' in df.columns else 0,
            'median_uptime': df['uptime'].median() if 'uptime' in df.columns else 0,
            'avg_bandwidth': df['bandwidth'].mean() if 'bandwidth' in df.columns else 0,
            'total_bandwidth': df['bandwidth'].sum() if 'bandwidth' in df.columns else 0,
        }
    
    def _extract_geographic_distribution(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Extract geographic distribution metrics."""
        features = {}
        
        if 'country' in df.columns:
            country_counts = df['country'].value_counts()
            
            # Top countries
            features['top_country'] = country_counts.index[0] if len(country_counts) > 0 else 'XX'
            features['top_country_count'] = int(country_counts.iloc[0]) if len(country_counts) > 0 else 0
            features['top_country_percentage'] = (
                country_counts.iloc[0] / len(df) * 100 if len(country_counts) > 0 else 0
            )
            
            # Geographic concentration (Herfindahl index)
            country_shares = country_counts / len(df)
            features['geographic_concentration'] = float((country_shares ** 2).sum())
            
            # Geographic diversity (entropy)
            features['geographic_diversity'] = float(-np.sum(
                country_shares * np.log2(country_shares + 1e-10)
            ))
            
            # Specific country counts
            for country in ['US', 'DE', 'FR', 'NL', 'GB']:
                count = int(country_counts.get(country, 0))
                features[f'country_{country}_count'] = count
                features[f'country_{country}_percentage'] = count / len(df) * 100
        
        return features
    
    def _extract_role_distribution(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Extract relay role distribution."""
        features = {}
        
        # Count by role
        if 'role' in df.columns:
            role_counts = df['role'].value_counts()
            
            features['exit_count'] = int(role_counts.get('Exit', 0))
            features['guard_count'] = int(role_counts.get('Guard', 0))
            features['middle_count'] = int(role_counts.get('Middle', 0))
            
            features['exit_percentage'] = features['exit_count'] / len(df) * 100
            features['guard_percentage'] = features['guard_count'] / len(df) * 100
            features['middle_percentage'] = features['middle_count'] / len(df) * 100
        
        # Count by flags
        if 'is_exit' in df.columns:
            features['exit_flag_count'] = int(df['is_exit'].sum())
        if 'is_guard' in df.columns:
            features['guard_flag_count'] = int(df['is_guard'].sum())
        
        # Running relays
        if 'is_running' in df.columns:
            features['running_count'] = int(df['is_running'].sum())
            features['running_percentage'] = features['running_count'] / len(df) * 100
        elif 'flags' in df.columns:
            running = df['flags'].apply(
                lambda x: 'Running' in x if isinstance(x, list) else False
            ).sum()
            features['running_count'] = int(running)
            features['running_percentage'] = running / len(df) * 100
        
        return features
    
    def _extract_bandwidth_distribution(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Extract bandwidth distribution metrics."""
        features = {}
        
        if 'bandwidth' in df.columns:
            bandwidth = df['bandwidth'].dropna()
            
            if len(bandwidth) > 0:
                # Basic stats
                features['bandwidth_mean'] = float(bandwidth.mean())
                features['bandwidth_median'] = float(bandwidth.median())
                features['bandwidth_std'] = float(bandwidth.std())
                features['bandwidth_min'] = float(bandwidth.min())
                features['bandwidth_max'] = float(bandwidth.max())
                
                # Percentiles
                features['bandwidth_p25'] = float(bandwidth.quantile(0.25))
                features['bandwidth_p75'] = float(bandwidth.quantile(0.75))
                features['bandwidth_p90'] = float(bandwidth.quantile(0.90))
                features['bandwidth_p95'] = float(bandwidth.quantile(0.95))
                
                # Distribution shape
                features['bandwidth_skewness'] = float(bandwidth.skew())
                features['bandwidth_kurtosis'] = float(bandwidth.kurtosis())
                
                # Concentration
                features['bandwidth_gini'] = self._calculate_gini(bandwidth.values)
                
                # High-bandwidth relays
                high_bw_threshold = bandwidth.quantile(0.90)
                high_bw_count = (bandwidth >= high_bw_threshold).sum()
                features['high_bandwidth_count'] = int(high_bw_count)
                features['high_bandwidth_percentage'] = high_bw_count / len(bandwidth) * 100
        
        return features
    
    def _extract_network_health(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Extract network health indicators."""
        features = {}
        
        # Flag-based health
        if 'flags' in df.columns:
            flag_counts = df['flags'].apply(lambda x: len(x) if isinstance(x, list) else 0)
            features['avg_flags_per_relay'] = float(flag_counts.mean())
            
            # Healthy relays (Running + Stable + Valid)
            healthy = df['flags'].apply(
                lambda x: all(flag in x for flag in ['Running', 'Stable', 'Valid'])
                if isinstance(x, list) else False
            ).sum()
            features['healthy_relay_count'] = int(healthy)
            features['healthy_relay_percentage'] = healthy / len(df) * 100
        
        # Uptime-based health
        if 'uptime' in df.columns:
            uptime = df['uptime'].dropna()
            if len(uptime) > 0:
                # Long-running relays (>30 days)
                long_running = (uptime > 30 * 24 * 3600).sum()
                features['long_running_count'] = int(long_running)
                features['long_running_percentage'] = long_running / len(uptime) * 100
                
                # New relays (<1 day)
                new_relays = (uptime < 24 * 3600).sum()
                features['new_relay_count'] = int(new_relays)
                features['new_relay_percentage'] = new_relays / len(uptime) * 100
        
        # Network capacity
        if 'bandwidth' in df.columns and 'is_running' in df.columns:
            running_bandwidth = df[df['is_running']]['bandwidth'].sum()
            total_bandwidth = df['bandwidth'].sum()
            features['active_bandwidth_ratio'] = (
                running_bandwidth / total_bandwidth if total_bandwidth > 0 else 0
            )
        
        return features
    
    def _extract_diversity_metrics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Extract network diversity metrics."""
        features = {}
        
        # AS diversity (if available)
        if 'as_number' in df.columns:
            as_counts = df['as_number'].value_counts()
            as_shares = as_counts / len(df)
            features['as_diversity'] = float(-np.sum(as_shares * np.log2(as_shares + 1e-10)))
            features['unique_as_count'] = int(df['as_number'].nunique())
        
        # Platform diversity
        if 'platform' in df.columns:
            platform_counts = df['platform'].value_counts()
            features['unique_platforms'] = int(len(platform_counts))
            
            # Most common platform
            if len(platform_counts) > 0:
                features['top_platform'] = str(platform_counts.index[0])
                features['top_platform_percentage'] = (
                    platform_counts.iloc[0] / len(df) * 100
                )
        
        # Version diversity
        if 'tor_version' in df.columns:
            version_counts = df['tor_version'].value_counts()
            features['unique_versions'] = int(len(version_counts))
            
            if len(version_counts) > 0:
                features['top_version'] = str(version_counts.index[0])
                features['top_version_percentage'] = (
                    version_counts.iloc[0] / len(df) * 100
                )
        
        return features
    
    @staticmethod
    def _calculate_gini(values: np.ndarray) -> float:
        """
        Calculate Gini coefficient for inequality measurement.
        
        Args:
            values: Array of values
            
        Returns:
            Gini coefficient (0 = perfect equality, 1 = perfect inequality)
        """
        if len(values) == 0:
            return 0.0
        
        sorted_values = np.sort(values)
        n = len(values)
        index = np.arange(1, n + 1)
        
        gini = (2 * np.sum(index * sorted_values)) / (n * np.sum(sorted_values)) - (n + 1) / n
        
        return float(gini)
    
    def get_feature_names(self) -> List[str]:
        """Get list of extracted feature names."""
        return self.feature_names
