"""
KANDARI - Temporal Feature Engineering
Extract time-series features from TOR network snapshots
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class TemporalFeatureExtractor:
    """
    Extract temporal features from TOR network snapshots.
    
    Features include:
    - Rolling statistics (mean, std, min, max)
    - Trend analysis
    - Variance and stability metrics
    - Time-of-day patterns
    - Anomaly indicators
    """
    
    def __init__(self, window_hours: int = 24):
        """
        Initialize temporal feature extractor.
        
        Args:
            window_hours: Default rolling window size in hours
        """
        self.window_hours = window_hours
        self.feature_names = []
        logger.info(f"Temporal feature extractor initialized (window={window_hours}h)")
    
    def extract_temporal_features(
        self,
        relay_history: pd.DataFrame,
        fingerprint: str,
        window_hours: Optional[int] = None
    ) -> pd.DataFrame:
        """
        Extract temporal features for a specific relay.
        
        Args:
            relay_history: DataFrame with relay history (sorted by timestamp)
            fingerprint: Relay fingerprint to analyze
            window_hours: Rolling window size (uses default if None)
            
        Returns:
            DataFrame with temporal features
        """
        if window_hours is None:
            window_hours = self.window_hours
        
        # Filter for specific relay
        relay_df = relay_history[relay_history['fingerprint'] == fingerprint].copy()
        
        if len(relay_df) == 0:
            logger.warning(f"No history found for relay {fingerprint}")
            return pd.DataFrame()
        
        # Sort by timestamp
        relay_df = relay_df.sort_values('timestamp')
        relay_df['timestamp'] = pd.to_datetime(relay_df['timestamp'])
        relay_df = relay_df.set_index('timestamp')
        
        features = pd.DataFrame(index=relay_df.index)
        
        # Extract all feature types
        features = pd.concat([
            features,
            self._extract_rolling_stats(relay_df, window_hours),
            self._extract_trend_features(relay_df, window_hours),
            self._extract_variance_features(relay_df, window_hours),
            self._extract_activity_patterns(relay_df),
            self._extract_change_features(relay_df)
        ], axis=1)
        
        features['fingerprint'] = fingerprint
        
        self.feature_names = [col for col in features.columns if col != 'fingerprint']
        
        return features.reset_index()
    
    def extract_network_temporal_features(
        self,
        snapshots: List[Dict[str, Any]],
        window_hours: Optional[int] = None
    ) -> pd.DataFrame:
        """
        Extract temporal features for entire network snapshots.
        
        Args:
            snapshots: List of network snapshot dictionaries
            window_hours: Rolling window size
            
        Returns:
            DataFrame with network-level temporal features
        """
        if not snapshots:
            logger.warning("No snapshots provided")
            return pd.DataFrame()
        
        if window_hours is None:
            window_hours = self.window_hours
        
        # Convert to DataFrame
        df = pd.DataFrame(snapshots)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp').set_index('timestamp')
        
        features = pd.DataFrame(index=df.index)
        
        # Network-level statistics
        features = pd.concat([
            features,
            self._extract_network_rolling_stats(df, window_hours),
            self._extract_network_growth(df, window_hours),
            self._extract_network_stability(df, window_hours)
        ], axis=1)
        
        return features.reset_index()
    
    def _extract_rolling_stats(
        self,
        df: pd.DataFrame,
        window_hours: int
    ) -> pd.DataFrame:
        """Extract rolling window statistics."""
        features = pd.DataFrame(index=df.index)
        window = f'{window_hours}H'
        
        # Bandwidth rolling stats
        if 'bandwidth' in df.columns:
            features['bandwidth_rolling_mean'] = df['bandwidth'].rolling(window).mean()
            features['bandwidth_rolling_std'] = df['bandwidth'].rolling(window).std()
            features['bandwidth_rolling_min'] = df['bandwidth'].rolling(window).min()
            features['bandwidth_rolling_max'] = df['bandwidth'].rolling(window).max()
            
            # Bandwidth range
            features['bandwidth_rolling_range'] = (
                features['bandwidth_rolling_max'] - features['bandwidth_rolling_min']
            )
        
        # Uptime rolling stats
        if 'uptime' in df.columns:
            features['uptime_rolling_mean'] = df['uptime'].rolling(window).mean()
            features['uptime_rolling_std'] = df['uptime'].rolling(window).std()
        
        # Flag count rolling stats
        if 'flags' in df.columns:
            flag_counts = df['flags'].apply(lambda x: len(x) if isinstance(x, list) else 0)
            features['flags_rolling_mean'] = flag_counts.rolling(window).mean()
            features['flags_rolling_std'] = flag_counts.rolling(window).std()
        
        return features.fillna(0)
    
    def _extract_trend_features(
        self,
        df: pd.DataFrame,
        window_hours: int
    ) -> pd.DataFrame:
        """Extract trend indicators."""
        features = pd.DataFrame(index=df.index)
        window = f'{window_hours}H'
        
        # Bandwidth trend
        if 'bandwidth' in df.columns:
            # Simple moving average trend
            sma_short = df['bandwidth'].rolling(f'{window_hours//2}H').mean()
            sma_long = df['bandwidth'].rolling(window).mean()
            
            features['bandwidth_trend'] = np.where(
                sma_long > 0,
                (sma_short - sma_long) / sma_long,
                0
            )
            
            features['bandwidth_trend_positive'] = (features['bandwidth_trend'] > 0).astype(int)
            features['bandwidth_trend_negative'] = (features['bandwidth_trend'] < 0).astype(int)
        
        # Uptime trend
        if 'uptime' in df.columns:
            features['uptime_trend'] = df['uptime'].diff().fillna(0)
            features['uptime_increasing'] = (features['uptime_trend'] > 0).astype(int)
        
        return features.fillna(0)
    
    def _extract_variance_features(
        self,
        df: pd.DataFrame,
        window_hours: int
    ) -> pd.DataFrame:
        """Extract variance and stability metrics."""
        features = pd.DataFrame(index=df.index)
        window = f'{window_hours}H'
        
        # Bandwidth variance
        if 'bandwidth' in df.columns:
            rolling_mean = df['bandwidth'].rolling(window).mean()
            rolling_std = df['bandwidth'].rolling(window).std()
            
            # Coefficient of variation (normalized volatility)
            features['bandwidth_cv'] = np.where(
                rolling_mean > 0,
                rolling_std / rolling_mean,
                0
            )
            
            # Stability score (inverse of CV)
            features['bandwidth_stability'] = np.clip(1 - features['bandwidth_cv'], 0, 1)
        
        # Role consistency
        if 'role' in df.columns:
            # Count role changes in window
            features['role_changes'] = (
                df['role'].rolling(window).apply(
                    lambda x: len(set(x)) - 1,
                    raw=False
                )
            )
            features['role_consistent'] = (features['role_changes'] == 0).astype(int)
        
        # Country consistency
        if 'country' in df.columns:
            features['country_changes'] = (
                df['country'].rolling(window).apply(
                    lambda x: len(set(x)) - 1,
                    raw=False
                )
            )
            features['country_consistent'] = (features['country_changes'] == 0).astype(int)
        
        return features.fillna(0)
    
    def _extract_activity_patterns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract time-of-day and day-of-week patterns."""
        features = pd.DataFrame(index=df.index)
        
        # Hour-based patterns
        features['hour'] = df.index.hour
        features['is_business_hours'] = df.index.hour.isin(range(9, 18)).astype(int)
        features['is_night_hours'] = df.index.hour.isin(range(0, 6)).astype(int)
        features['is_peak_hours'] = df.index.hour.isin(range(18, 23)).astype(int)
        
        # Day-based patterns
        features['day_of_week'] = df.index.dayofweek
        features['is_weekday'] = df.index.dayofweek.isin(range(0, 5)).astype(int)
        features['is_weekend'] = df.index.dayofweek.isin([5, 6]).astype(int)
        
        # Activity frequency (observations per day)
        features['observations_per_day'] = df.groupby(df.index.date).cumcount() + 1
        
        return features
    
    def _extract_change_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract change and delta features."""
        features = pd.DataFrame(index=df.index)
        
        # Bandwidth changes
        if 'bandwidth' in df.columns:
            features['bandwidth_delta'] = df['bandwidth'].diff().fillna(0)
            features['bandwidth_pct_change'] = df['bandwidth'].pct_change().fillna(0)
            
            # Significant changes
            features['bandwidth_spike'] = (
                features['bandwidth_pct_change'] > 0.5
            ).astype(int)
            features['bandwidth_drop'] = (
                features['bandwidth_pct_change'] < -0.5
            ).astype(int)
        
        # Flag changes
        if 'flags' in df.columns:
            flag_counts = df['flags'].apply(lambda x: len(x) if isinstance(x, list) else 0)
            features['flags_delta'] = flag_counts.diff().fillna(0)
            features['flags_gained'] = (features['flags_delta'] > 0).astype(int)
            features['flags_lost'] = (features['flags_delta'] < 0).astype(int)
        
        # Time since last observation
        features['time_since_last_obs'] = df.index.to_series().diff().dt.total_seconds() / 3600
        features['time_since_last_obs'] = features['time_since_last_obs'].fillna(0)
        
        return features
    
    def _extract_network_rolling_stats(
        self,
        df: pd.DataFrame,
        window_hours: int
    ) -> pd.DataFrame:
        """Extract network-level rolling statistics."""
        features = pd.DataFrame(index=df.index)
        window = f'{window_hours}H'
        
        # Total relays
        if 'total_relays' in df.columns:
            features['total_relays_mean'] = df['total_relays'].rolling(window).mean()
            features['total_relays_std'] = df['total_relays'].rolling(window).std()
            features['total_relays_min'] = df['total_relays'].rolling(window).min()
            features['total_relays_max'] = df['total_relays'].rolling(window).max()
        
        # Active relays
        if 'active_relays' in df.columns:
            features['active_relays_mean'] = df['active_relays'].rolling(window).mean()
            features['active_relays_std'] = df['active_relays'].rolling(window).std()
        
        # Exit nodes
        if 'exit_nodes' in df.columns:
            features['exit_nodes_mean'] = df['exit_nodes'].rolling(window).mean()
            features['exit_nodes_std'] = df['exit_nodes'].rolling(window).std()
        
        # Total bandwidth
        if 'total_bandwidth' in df.columns:
            features['total_bandwidth_mean'] = df['total_bandwidth'].rolling(window).mean()
            features['total_bandwidth_std'] = df['total_bandwidth'].rolling(window).std()
        
        return features.fillna(0)
    
    def _extract_network_growth(
        self,
        df: pd.DataFrame,
        window_hours: int
    ) -> pd.DataFrame:
        """Extract network growth metrics."""
        features = pd.DataFrame(index=df.index)
        
        # Relay growth
        if 'total_relays' in df.columns:
            features['relay_growth'] = df['total_relays'].diff().fillna(0)
            features['relay_growth_rate'] = df['total_relays'].pct_change().fillna(0)
            
            # Growth trend
            features['relay_growth_positive'] = (features['relay_growth'] > 0).astype(int)
            features['relay_growth_negative'] = (features['relay_growth'] < 0).astype(int)
        
        # Exit node growth
        if 'exit_nodes' in df.columns:
            features['exit_growth'] = df['exit_nodes'].diff().fillna(0)
            features['exit_growth_rate'] = df['exit_nodes'].pct_change().fillna(0)
        
        # Bandwidth growth
        if 'total_bandwidth' in df.columns:
            features['bandwidth_growth'] = df['total_bandwidth'].diff().fillna(0)
            features['bandwidth_growth_rate'] = df['total_bandwidth'].pct_change().fillna(0)
        
        return features.fillna(0)
    
    def _extract_network_stability(
        self,
        df: pd.DataFrame,
        window_hours: int
    ) -> pd.DataFrame:
        """Extract network stability metrics."""
        features = pd.DataFrame(index=df.index)
        window = f'{window_hours}H'
        
        # Active ratio stability
        if 'total_relays' in df.columns and 'active_relays' in df.columns:
            active_ratio = df['active_relays'] / df['total_relays'].replace(0, 1)
            features['active_ratio'] = active_ratio
            features['active_ratio_mean'] = active_ratio.rolling(window).mean()
            features['active_ratio_std'] = active_ratio.rolling(window).std()
        
        # Exit ratio stability
        if 'total_relays' in df.columns and 'exit_nodes' in df.columns:
            exit_ratio = df['exit_nodes'] / df['total_relays'].replace(0, 1)
            features['exit_ratio'] = exit_ratio
            features['exit_ratio_mean'] = exit_ratio.rolling(window).mean()
            features['exit_ratio_std'] = exit_ratio.rolling(window).std()
        
        return features.fillna(0)
    
    def get_feature_names(self) -> List[str]:
        """Get list of extracted feature names."""
        return self.feature_names
