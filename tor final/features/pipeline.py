"""
KANDARI - Feature Engineering Pipeline
Main pipeline for converting raw TOR data to ML-ready features
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
import logging

from .relay_features import RelayFeatureExtractor
from .temporal_features import TemporalFeatureExtractor
from .network_features import NetworkFeatureExtractor

logger = logging.getLogger(__name__)


class FeaturePipeline:
    """
    Complete feature engineering pipeline for TOR network data.
    
    Combines relay-level, temporal, and network-level features.
    """
    
    def __init__(self, window_hours: int = 24):
        """
        Initialize feature pipeline.
        
        Args:
            window_hours: Default rolling window size for temporal features
        """
        self.relay_extractor = RelayFeatureExtractor()
        self.temporal_extractor = TemporalFeatureExtractor(window_hours=window_hours)
        self.network_extractor = NetworkFeatureExtractor()
        
        self.window_hours = window_hours
        
        logger.info(f"Feature pipeline initialized (window={window_hours}h)")
    
    def extract_relay_features(
        self,
        relay_data: List[Dict[str, Any]]
    ) -> pd.DataFrame:
        """
        Extract relay-level features.
        
        Args:
            relay_data: List of relay dictionaries from MongoDB
            
        Returns:
            DataFrame with relay features
        """
        logger.info(f"Extracting relay features from {len(relay_data)} relays")
        
        features = self.relay_extractor.extract_features(relay_data)
        
        logger.info(f"Extracted {len(features.columns)-1} relay features")
        
        return features
    
    def extract_temporal_features(
        self,
        relay_history: pd.DataFrame,
        fingerprint: str,
        window_hours: Optional[int] = None
    ) -> pd.DataFrame:
        """
        Extract temporal features for a specific relay.
        
        Args:
            relay_history: DataFrame with relay history
            fingerprint: Relay fingerprint
            window_hours: Rolling window size (uses default if None)
            
        Returns:
            DataFrame with temporal features
        """
        logger.info(f"Extracting temporal features for relay {fingerprint}")
        
        features = self.temporal_extractor.extract_temporal_features(
            relay_history,
            fingerprint,
            window_hours
        )
        
        return features
    
    def extract_network_features(
        self,
        relay_data: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Extract network-level features.
        
        Args:
            relay_data: List of relay dictionaries
            
        Returns:
            Dictionary of network features
        """
        logger.info(f"Extracting network features from {len(relay_data)} relays")
        
        features = self.network_extractor.extract_network_features(relay_data)
        
        logger.info(f"Extracted {len(features)} network features")
        
        return features
    
    def extract_all_features(
        self,
        relay_data: List[Dict[str, Any]],
        include_temporal: bool = False,
        relay_history: Optional[pd.DataFrame] = None
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Extract all features (relay + network).
        
        Args:
            relay_data: List of relay dictionaries
            include_temporal: Whether to include temporal features
            relay_history: Historical data for temporal features
            
        Returns:
            Tuple of (relay_features_df, network_features_dict)
        """
        logger.info("Extracting all features")
        
        # Relay features
        relay_features = self.extract_relay_features(relay_data)
        
        # Network features
        network_features = self.extract_network_features(relay_data)
        
        # Temporal features (if requested)
        if include_temporal and relay_history is not None:
            logger.info("Adding temporal features")
            # This would require joining temporal features per relay
            # For now, we'll skip this in the combined extraction
            pass
        
        return relay_features, network_features
    
    def prepare_for_ml(
        self,
        features_df: pd.DataFrame,
        target_column: Optional[str] = None,
        scale: bool = True,
        handle_missing: str = 'mean'
    ) -> Tuple[pd.DataFrame, Optional[pd.Series]]:
        """
        Prepare features for machine learning.
        
        Args:
            features_df: DataFrame with extracted features
            target_column: Name of target column (if supervised learning)
            scale: Whether to scale features
            handle_missing: How to handle missing values ('mean', 'median', 'zero', 'drop')
            
        Returns:
            Tuple of (prepared_features, target) or (prepared_features, None)
        """
        logger.info("Preparing features for ML")
        
        df = features_df.copy()
        
        # Separate target if specified
        target = None
        if target_column and target_column in df.columns:
            target = df[target_column]
            df = df.drop(columns=[target_column])
        
        # Remove non-numeric columns (except fingerprint)
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        non_numeric = [col for col in df.columns if col not in numeric_cols and col != 'fingerprint']
        
        if non_numeric:
            logger.info(f"Dropping non-numeric columns: {non_numeric}")
            df = df.drop(columns=non_numeric)
        
        # Handle missing values
        if handle_missing == 'mean':
            df = df.fillna(df.mean())
        elif handle_missing == 'median':
            df = df.fillna(df.median())
        elif handle_missing == 'zero':
            df = df.fillna(0)
        elif handle_missing == 'drop':
            df = df.dropna()
        
        # Handle infinite values
        df = df.replace([np.inf, -np.inf], np.nan)
        df = df.fillna(0)
        
        # Scale features if requested
        if scale:
            from sklearn.preprocessing import StandardScaler
            
            # Don't scale fingerprint column
            feature_cols = [col for col in df.columns if col != 'fingerprint']
            
            if feature_cols:
                scaler = StandardScaler()
                df[feature_cols] = scaler.fit_transform(df[feature_cols])
                
                logger.info("Features scaled using StandardScaler")
        
        logger.info(f"Prepared {len(df.columns)} features for ML")
        
        return df, target
    
    def get_feature_summary(self) -> Dict[str, Any]:
        """
        Get summary of available features.
        
        Returns:
            Dictionary with feature counts and names by category
        """
        relay_features = self.relay_extractor.get_feature_names()
        temporal_features = self.temporal_extractor.get_feature_names()
        network_features = self.network_extractor.get_feature_names()
        
        relay_groups = self.relay_extractor.get_feature_importance_groups()
        
        summary = {
            'total_relay_features': len(relay_features),
            'total_temporal_features': len(temporal_features),
            'total_network_features': len(network_features),
            'relay_feature_groups': {
                group: len(features) for group, features in relay_groups.items()
            },
            'relay_features': relay_features,
            'temporal_features': temporal_features,
            'network_features': network_features
        }
        
        return summary


def create_feature_dataframe(
    relay_data: List[Dict[str, Any]],
    window_hours: int = 24
) -> pd.DataFrame:
    """
    Convenience function to create feature DataFrame from relay data.
    
    Args:
        relay_data: List of relay dictionaries
        window_hours: Rolling window size for temporal features
        
    Returns:
        DataFrame with extracted features
    """
    pipeline = FeaturePipeline(window_hours=window_hours)
    features = pipeline.extract_relay_features(relay_data)
    
    return features


def create_ml_ready_features(
    relay_data: List[Dict[str, Any]],
    window_hours: int = 24,
    scale: bool = True
) -> pd.DataFrame:
    """
    Convenience function to create ML-ready features.
    
    Args:
        relay_data: List of relay dictionaries
        window_hours: Rolling window size
        scale: Whether to scale features
        
    Returns:
        DataFrame with ML-ready features
    """
    pipeline = FeaturePipeline(window_hours=window_hours)
    features = pipeline.extract_relay_features(relay_data)
    ml_features, _ = pipeline.prepare_for_ml(features, scale=scale)
    
    return ml_features
