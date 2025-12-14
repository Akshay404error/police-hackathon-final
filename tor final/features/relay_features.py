"""
KANDARI - Relay Feature Engineering
Extract features from individual TOR relay data
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class RelayFeatureExtractor:
    """
    Extract ML-ready features from TOR relay data.
    
    Features include:
    - Uptime stability metrics
    - Bandwidth statistics
    - Role consistency
    - Geographic patterns
    - Temporal activity
    """
    
    def __init__(self):
        """Initialize relay feature extractor."""
        self.feature_names = []
        logger.info("Relay feature extractor initialized")
    
    def extract_features(
        self,
        relay_data: List[Dict[str, Any]],
        time_window_hours: int = 24
    ) -> pd.DataFrame:
        """
        Extract features from relay data.
        
        Args:
            relay_data: List of relay dictionaries from MongoDB
            time_window_hours: Time window for rolling statistics
            
        Returns:
            DataFrame with extracted features
        """
        if not relay_data:
            logger.warning("No relay data provided")
            return pd.DataFrame()
        
        # Convert to DataFrame
        df = pd.DataFrame(relay_data)
        
        # Extract all feature types
        features = pd.DataFrame()
        features['fingerprint'] = df['fingerprint']
        
        # Basic features
        basic_features = self._extract_basic_features(df)
        features = pd.concat([features, basic_features], axis=1)
        
        # Uptime features
        uptime_features = self._extract_uptime_features(df)
        features = pd.concat([features, uptime_features], axis=1)
        
        # Bandwidth features
        bandwidth_features = self._extract_bandwidth_features(df)
        features = pd.concat([features, bandwidth_features], axis=1)
        
        # Role features
        role_features = self._extract_role_features(df)
        features = pd.concat([features, role_features], axis=1)
        
        # Geographic features
        geo_features = self._extract_geographic_features(df)
        features = pd.concat([features, geo_features], axis=1)
        
        # Temporal features
        temporal_features = self._extract_temporal_features(df)
        features = pd.concat([features, temporal_features], axis=1)
        
        # Flag features
        flag_features = self._extract_flag_features(df)
        features = pd.concat([features, flag_features], axis=1)
        
        self.feature_names = [col for col in features.columns if col != 'fingerprint']
        
        logger.info(f"Extracted {len(self.feature_names)} features from {len(relay_data)} relays")
        
        return features
    
    def _extract_basic_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract basic relay features."""
        features = pd.DataFrame()
        
        # Port information
        features['or_port'] = df['or_port'].fillna(0) if 'or_port' in df.columns else 0
        features['has_dir_port'] = df['dir_port'].notna().astype(int) if 'dir_port' in df.columns else 0
        
        # Bandwidth
        features['bandwidth'] = df['bandwidth'].fillna(0) if 'bandwidth' in df.columns else 0
        features['bandwidth_rate'] = df['bandwidth_rate'].fillna(0) if 'bandwidth_rate' in df.columns else 0
        features['bandwidth_burst'] = df['bandwidth_burst'].fillna(0) if 'bandwidth_burst' in df.columns else 0
        features['observed_bandwidth'] = df['observed_bandwidth'].fillna(0) if 'observed_bandwidth' in df.columns else 0
        
        # Consensus weight
        features['consensus_weight'] = df['consensus_weight'].fillna(0) if 'consensus_weight' in df.columns else 0
        
        return features
    
    def _extract_uptime_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract uptime stability features."""
        features = pd.DataFrame()
        
        # Raw uptime
        features['uptime_seconds'] = df.get('uptime', 0).fillna(0)
        features['uptime_hours'] = features['uptime_seconds'] / 3600
        features['uptime_days'] = features['uptime_hours'] / 24
        
        # Uptime percentage (if available)
        features['uptime_percentage'] = df.get('uptime_percentage', 100).fillna(100)
        
        # Uptime stability score (0-1)
        features['uptime_stability'] = np.clip(features['uptime_percentage'] / 100, 0, 1)
        
        # Categorize uptime
        features['uptime_category'] = pd.cut(
            features['uptime_days'],
            bins=[0, 1, 7, 30, 90, float('inf')],
            labels=[0, 1, 2, 3, 4]  # 0=new, 1=day, 2=week, 3=month, 4=veteran
        ).astype(int)
        
        return features
    
    def _extract_bandwidth_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract bandwidth-related features."""
        features = pd.DataFrame()
        
        # Bandwidth metrics
        bandwidth = df.get('bandwidth', 0).fillna(0)
        bandwidth_rate = df.get('bandwidth_rate', 0).fillna(0)
        bandwidth_burst = df.get('bandwidth_burst', 0).fillna(0)
        observed = df.get('observed_bandwidth', 0).fillna(0)
        
        # Bandwidth ratios
        features['bandwidth_burst_ratio'] = np.where(
            bandwidth_rate > 0,
            bandwidth_burst / bandwidth_rate,
            0
        )
        
        features['observed_vs_rate_ratio'] = np.where(
            bandwidth_rate > 0,
            observed / bandwidth_rate,
            0
        )
        
        # Bandwidth consistency
        features['bandwidth_consistency'] = np.where(
            (bandwidth > 0) & (observed > 0),
            1 - abs(bandwidth - observed) / max(bandwidth.max(), observed.max()),
            0
        )
        
        # Log-scaled bandwidth (for ML models)
        features['log_bandwidth'] = np.log1p(bandwidth)
        features['log_observed_bandwidth'] = np.log1p(observed)
        
        # Bandwidth category
        features['bandwidth_category'] = pd.cut(
            bandwidth,
            bins=[0, 1e6, 10e6, 50e6, 100e6, float('inf')],
            labels=[0, 1, 2, 3, 4]  # 0=low, 1=medium, 2=high, 3=very_high, 4=extreme
        ).astype(int)
        
        return features
    
    def _extract_role_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract relay role features."""
        features = pd.DataFrame()
        
        # Role one-hot encoding
        features['is_exit'] = df.get('is_exit', False).astype(int)
        features['is_guard'] = df.get('is_guard', False).astype(int)
        features['is_middle'] = ((~df.get('is_exit', False)) & (~df.get('is_guard', False))).astype(int)
        
        # Role from string
        role = df.get('role', 'Unknown')
        features['role_exit'] = (role == 'Exit').astype(int)
        features['role_guard'] = (role == 'Guard').astype(int)
        features['role_middle'] = (role == 'Middle').astype(int)
        
        # Combine role indicators
        features['is_exit_final'] = (features['is_exit'] | features['role_exit']).astype(int)
        features['is_guard_final'] = (features['is_guard'] | features['role_guard']).astype(int)
        
        return features
    
    def _extract_geographic_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract geographic consistency features."""
        features = pd.DataFrame()
        
        # Country presence
        features['has_country'] = df['country'].notna().astype(int) if 'country' in df.columns else 0
        
        # Country code (will need encoding for ML)
        country = df.get('country', 'XX').fillna('XX')
        features['country_code'] = country
        
        # Common countries (one-hot for top countries)
        top_countries = ['US', 'DE', 'FR', 'NL', 'GB', 'RU', 'CA', 'SE']
        for cc in top_countries:
            features[f'country_{cc}'] = (country == cc).astype(int)
        
        features['country_other'] = (~country.isin(top_countries)).astype(int)
        
        return features
    
    def _extract_temporal_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract time-based activity features."""
        features = pd.DataFrame()
        
        # Parse timestamps
        if 'timestamp' in df.columns:
            timestamps = pd.to_datetime(df['timestamp'])
            
            # Hour of day
            features['hour_of_day'] = timestamps.dt.hour
            features['is_peak_hour'] = timestamps.dt.hour.isin(range(18, 23)).astype(int)
            features['is_night_hour'] = timestamps.dt.hour.isin(range(0, 6)).astype(int)
            
            # Day of week
            features['day_of_week'] = timestamps.dt.dayofweek
            features['is_weekend'] = timestamps.dt.dayofweek.isin([5, 6]).astype(int)
            
            # Cyclical encoding for hour (preserves circular nature)
            features['hour_sin'] = np.sin(2 * np.pi * timestamps.dt.hour / 24)
            features['hour_cos'] = np.cos(2 * np.pi * timestamps.dt.hour / 24)
            
            # Cyclical encoding for day of week
            features['day_sin'] = np.sin(2 * np.pi * timestamps.dt.dayofweek / 7)
            features['day_cos'] = np.cos(2 * np.pi * timestamps.dt.dayofweek / 7)
        else:
            # Default values if no timestamp
            features['hour_of_day'] = 0
            features['is_peak_hour'] = 0
            features['is_night_hour'] = 0
            features['day_of_week'] = 0
            features['is_weekend'] = 0
            features['hour_sin'] = 0
            features['hour_cos'] = 0
            features['day_sin'] = 0
            features['day_cos'] = 0
        
        # Time since last seen
        if 'last_seen' in df.columns:
            last_seen = pd.to_datetime(df['last_seen'])
            now = pd.Timestamp.now()
            features['hours_since_seen'] = (now - last_seen).dt.total_seconds() / 3600
            features['is_recently_active'] = (features['hours_since_seen'] < 1).astype(int)
        else:
            features['hours_since_seen'] = 0
            features['is_recently_active'] = 1
        
        return features
    
    def _extract_flag_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract features from relay flags."""
        features = pd.DataFrame()
        
        # Common flags
        flag_columns = ['is_running', 'is_stable', 'is_fast', 'is_valid']
        flag_names = ['Running', 'Stable', 'Fast', 'Valid']
        
        for col, flag in zip(flag_columns, flag_names):
            if col in df.columns:
                features[f'flag_{flag.lower()}'] = df[col].astype(int)
            else:
                # Try to extract from flags array
                if 'flags' in df.columns:
                    features[f'flag_{flag.lower()}'] = df['flags'].apply(
                        lambda x: 1 if isinstance(x, list) and flag in x else 0
                    )
                else:
                    features[f'flag_{flag.lower()}'] = 0
        
        # Additional flags
        additional_flags = ['HSDir', 'V2Dir', 'Authority']
        if 'flags' in df.columns:
            for flag in additional_flags:
                features[f'flag_{flag.lower()}'] = df['flags'].apply(
                    lambda x: 1 if isinstance(x, list) and flag in x else 0
                )
        
        # Flag count
        if 'flags' in df.columns:
            features['flag_count'] = df['flags'].apply(
                lambda x: len(x) if isinstance(x, list) else 0
            )
        else:
            features['flag_count'] = 0
        
        # Flag quality score (weighted sum of important flags)
        features['flag_quality_score'] = (
            features.get('flag_running', 0) * 2 +
            features.get('flag_stable', 0) * 1.5 +
            features.get('flag_fast', 0) * 1.5 +
            features.get('flag_valid', 0) * 1
        ) / 6  # Normalize to 0-1
        
        return features
    
    def get_feature_names(self) -> List[str]:
        """Get list of extracted feature names."""
        return self.feature_names
    
    def get_feature_importance_groups(self) -> Dict[str, List[str]]:
        """
        Group features by category for analysis.
        
        Returns:
            Dictionary mapping category names to feature lists
        """
        groups = {
            'basic': [f for f in self.feature_names if f.startswith(('or_port', 'has_dir', 'bandwidth', 'consensus'))],
            'uptime': [f for f in self.feature_names if 'uptime' in f],
            'bandwidth': [f for f in self.feature_names if 'bandwidth' in f or 'observed' in f],
            'role': [f for f in self.feature_names if 'role' in f or 'is_exit' in f or 'is_guard' in f or 'is_middle' in f],
            'geographic': [f for f in self.feature_names if 'country' in f],
            'temporal': [f for f in self.feature_names if any(x in f for x in ['hour', 'day', 'weekend', 'peak', 'night', 'sin', 'cos', 'since'])],
            'flags': [f for f in self.feature_names if 'flag' in f]
        }
        
        return groups
