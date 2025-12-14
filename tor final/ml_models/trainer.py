"""
KANDARI - ML Model Trainer
Train ML models and store results in MongoDB
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
import logging
from datetime import datetime
from pathlib import Path

from .autoencoder import TORAutoencoder
from .lstm_model import TORLSTM
from features import FeaturePipeline
from database.helpers import MongoDBHelpers

logger = logging.getLogger(__name__)


class MLTrainer:
    """
    Train and manage ML models for TOR network analysis.
    
    Handles:
    - Data preparation
    - Model training
    - Result storage in MongoDB
    - Model evaluation
    """
    
    def __init__(self, model_dir: str = 'models'):
        """
        Initialize ML trainer.
        
        Args:
            model_dir: Directory to save models
        """
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
        self.feature_pipeline = FeaturePipeline()
        self.db_helpers = None
        
        try:
            self.db_helpers = MongoDBHelpers()
        except Exception as e:
            logger.warning(f"Could not connect to MongoDB: {e}")
        
        logger.info("ML Trainer initialized")
    
    def prepare_data_for_autoencoder(
        self,
        relay_data: List[Dict[str, Any]],
        test_size: float = 0.2
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Prepare data for autoencoder training.
        
        Args:
            relay_data: List of relay dictionaries
            test_size: Fraction of data for testing
            
        Returns:
            Tuple of (X_train, X_test)
        """
        logger.info(f"Preparing data for autoencoder from {len(relay_data)} relays")
        
        # Extract features
        features_df = self.feature_pipeline.extract_relay_features(relay_data)
        
        # Prepare for ML
        ml_features, _ = self.feature_pipeline.prepare_for_ml(
            features_df,
            scale=False,  # Autoencoder will scale
            handle_missing='mean'
        )
        
        # Remove fingerprint column
        if 'fingerprint' in ml_features.columns:
            ml_features = ml_features.drop(columns=['fingerprint'])
        
        # Convert to numpy
        X = ml_features.values
        
        # Split train/test
        split_idx = int(len(X) * (1 - test_size))
        X_train = X[:split_idx]
        X_test = X[split_idx:]
        
        logger.info(f"Data prepared: train={len(X_train)}, test={len(X_test)}, features={X.shape[1]}")
        
        return X_train, X_test
    
    def train_autoencoder(
        self,
        relay_data: List[Dict[str, Any]],
        encoding_dim: int = 32,
        epochs: int = 100,
        batch_size: int = 32,
        save_name: str = 'autoencoder'
    ) -> Dict[str, Any]:
        """
        Train autoencoder model.
        
        Args:
            relay_data: List of relay dictionaries
            encoding_dim: Encoding dimension
            epochs: Number of epochs
            batch_size: Batch size
            save_name: Model save name
            
        Returns:
            Training results
        """
        logger.info("=" * 80)
        logger.info("Training Autoencoder for Anomaly Detection")
        logger.info("=" * 80)
        
        # Prepare data
        X_train, X_test = self.prepare_data_for_autoencoder(relay_data)
        
        # Create model
        autoencoder = TORAutoencoder(
            input_dim=X_train.shape[1],
            encoding_dim=encoding_dim,
            hidden_dims=[64, 48],
            dropout_rate=0.2,
            model_dir=str(self.model_dir)
        )
        
        # Train
        train_results = autoencoder.train(
            X_train=X_train,
            X_val=X_test,
            epochs=epochs,
            batch_size=batch_size,
            patience=15
        )
        
        # Evaluate on test set
        test_scores, test_anomalies = autoencoder.detect_anomalies(X_test)
        
        # Save model
        autoencoder.save(save_name)
        
        # Prepare results
        results = {
            'model_type': 'autoencoder',
            'model_name': save_name,
            'input_dim': X_train.shape[1],
            'encoding_dim': encoding_dim,
            'train_samples': len(X_train),
            'test_samples': len(X_test),
            'training_results': train_results,
            'test_anomalies_detected': int(test_anomalies.sum()),
            'test_anomaly_rate': float(test_anomalies.mean()),
            'mean_test_score': float(test_scores.mean()),
            'std_test_score': float(test_scores.std()),
            'timestamp': datetime.now()
        }
        
        # Store in MongoDB
        if self.db_helpers:
            try:
                self._store_training_results(results)
            except Exception as e:
                logger.warning(f"Could not store results in MongoDB: {e}")
        
        logger.info("=" * 80)
        logger.info("Autoencoder Training Complete")
        logger.info(f"Test anomalies detected: {results['test_anomalies_detected']} ({results['test_anomaly_rate']*100:.2f}%)")
        logger.info("=" * 80)
        
        return results
    
    def prepare_data_for_lstm(
        self,
        relay_history: pd.DataFrame,
        sequence_length: int = 24,
        test_size: float = 0.2
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Prepare data for LSTM training.
        
        Args:
            relay_history: Historical relay data
            sequence_length: Sequence length
            test_size: Fraction for testing
            
        Returns:
            Tuple of (X_train, y_train, X_test, y_test)
        """
        logger.info(f"Preparing data for LSTM from {len(relay_history)} records")
        
        # Extract features
        features_df = self.feature_pipeline.extract_relay_features(
            relay_history.to_dict('records')
        )
        
        # Prepare for ML
        ml_features, _ = self.feature_pipeline.prepare_for_ml(
            features_df,
            scale=False,  # LSTM will scale
            handle_missing='mean'
        )
        
        # Remove fingerprint
        if 'fingerprint' in ml_features.columns:
            ml_features = ml_features.drop(columns=['fingerprint'])
        
        # Convert to numpy
        data = ml_features.values
        
        # Create LSTM instance to use its sequence creation
        lstm = TORLSTM(
            input_dim=data.shape[1],
            sequence_length=sequence_length
        )
        
        # Create sequences
        X, y = lstm.create_sequences(data, target_offset=1)
        
        # Split train/test
        split_idx = int(len(X) * (1 - test_size))
        X_train = X[:split_idx]
        y_train = y[:split_idx]
        X_test = X[split_idx:]
        y_test = y[split_idx:]
        
        logger.info(f"Sequences created: train={len(X_train)}, test={len(X_test)}")
        
        return X_train, y_train, X_test, y_test
    
    def train_lstm(
        self,
        relay_history: pd.DataFrame,
        sequence_length: int = 24,
        lstm_units: List[int] = [64, 32],
        epochs: int = 100,
        batch_size: int = 32,
        save_name: str = 'lstm'
    ) -> Dict[str, Any]:
        """
        Train LSTM model.
        
        Args:
            relay_history: Historical relay data
            sequence_length: Sequence length
            lstm_units: LSTM layer units
            epochs: Number of epochs
            batch_size: Batch size
            save_name: Model save name
            
        Returns:
            Training results
        """
        logger.info("=" * 80)
        logger.info("Training LSTM for Temporal Pattern Learning")
        logger.info("=" * 80)
        
        # Prepare data
        X_train, y_train, X_test, y_test = self.prepare_data_for_lstm(
            relay_history,
            sequence_length=sequence_length
        )
        
        # Create model
        lstm = TORLSTM(
            input_dim=X_train.shape[2],
            sequence_length=sequence_length,
            lstm_units=lstm_units,
            dense_units=[32],
            dropout_rate=0.2,
            model_dir=str(self.model_dir)
        )
        
        # Train
        train_results = lstm.train(
            X_train=X_train,
            y_train=y_train,
            X_val=X_test,
            y_val=y_test,
            epochs=epochs,
            batch_size=batch_size,
            patience=15
        )
        
        # Evaluate
        test_predictions = lstm.predict(X_test)
        test_errors = np.mean(np.square(y_test - test_predictions), axis=1)
        
        # Save model
        lstm.save(save_name)
        
        # Prepare results
        results = {
            'model_type': 'lstm',
            'model_name': save_name,
            'input_dim': X_train.shape[2],
            'sequence_length': sequence_length,
            'lstm_units': lstm_units,
            'train_sequences': len(X_train),
            'test_sequences': len(X_test),
            'training_results': train_results,
            'mean_test_error': float(test_errors.mean()),
            'std_test_error': float(test_errors.std()),
            'timestamp': datetime.now()
        }
        
        # Store in MongoDB
        if self.db_helpers:
            try:
                self._store_training_results(results)
            except Exception as e:
                logger.warning(f"Could not store results in MongoDB: {e}")
        
        logger.info("=" * 80)
        logger.info("LSTM Training Complete")
        logger.info(f"Mean test error: {results['mean_test_error']:.6f}")
        logger.info("=" * 80)
        
        return results
    
    def _store_training_results(self, results: Dict[str, Any]):
        """Store training results in MongoDB."""
        if not self.db_helpers:
            return
        
        collection = self.db_helpers.connection.get_collection('ml_training_results')
        collection.insert_one(results)
        logger.info(f"Training results stored in MongoDB")
    
    def store_anomaly_scores(
        self,
        fingerprints: List[str],
        anomaly_scores: np.ndarray,
        model_name: str = 'autoencoder'
    ):
        """
        Store anomaly scores in MongoDB.
        
        Args:
            fingerprints: List of relay fingerprints
            anomaly_scores: Anomaly scores
            model_name: Model name
        """
        if not self.db_helpers:
            logger.warning("No database connection, cannot store scores")
            return
        
        collection = self.db_helpers.connection.get_collection('anomalies')
        
        documents = []
        for fingerprint, score in zip(fingerprints, anomaly_scores):
            doc = {
                'fingerprint': fingerprint,
                'anomaly_score': float(score),
                'model': model_name,
                'timestamp': datetime.now(),
                'severity': 'high' if score > 0.8 else 'medium' if score > 0.5 else 'low'
            }
            documents.append(doc)
        
        if documents:
            collection.insert_many(documents)
            logger.info(f"Stored {len(documents)} anomaly scores in MongoDB")
