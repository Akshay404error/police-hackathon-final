"""
KANDARI - Autoencoder for Anomaly Detection
Unsupervised learning to detect anomalous TOR relay behavior
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
import logging
from pathlib import Path

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, Model
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
from sklearn.preprocessing import StandardScaler
import joblib

logger = logging.getLogger(__name__)


class TORAutoencoder:
    """
    Autoencoder for detecting anomalous TOR relay behavior.
    
    Uses unsupervised learning to learn normal relay patterns,
    then identifies anomalies based on reconstruction error.
    
    IMPORTANT: This model detects anomalous BEHAVIOR, not identity.
    It cannot and does not attempt to deanonymize TOR users.
    """
    
    def __init__(
        self,
        input_dim: int,
        encoding_dim: int = 32,
        hidden_dims: List[int] = [64, 48],
        dropout_rate: float = 0.2,
        model_dir: str = 'models'
    ):
        """
        Initialize autoencoder.
        
        Args:
            input_dim: Number of input features
            encoding_dim: Dimension of encoded representation
            hidden_dims: List of hidden layer dimensions
            dropout_rate: Dropout rate for regularization
            model_dir: Directory to save models
        """
        self.input_dim = input_dim
        self.encoding_dim = encoding_dim
        self.hidden_dims = hidden_dims
        self.dropout_rate = dropout_rate
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
        self.model = None
        self.encoder = None
        self.decoder = None
        self.scaler = StandardScaler()
        self.threshold = None
        self.history = None
        
        logger.info(f"Autoencoder initialized (input_dim={input_dim}, encoding_dim={encoding_dim})")
    
    def build_model(self):
        """Build autoencoder architecture."""
        # Input layer
        input_layer = layers.Input(shape=(self.input_dim,), name='input')
        
        # Encoder
        x = input_layer
        for i, dim in enumerate(self.hidden_dims):
            x = layers.Dense(dim, activation='relu', name=f'encoder_dense_{i}')(x)
            x = layers.BatchNormalization(name=f'encoder_bn_{i}')(x)
            x = layers.Dropout(self.dropout_rate, name=f'encoder_dropout_{i}')(x)
        
        # Bottleneck (encoded representation)
        encoded = layers.Dense(self.encoding_dim, activation='relu', name='encoded')(x)
        
        # Decoder
        x = encoded
        for i, dim in enumerate(reversed(self.hidden_dims)):
            x = layers.Dense(dim, activation='relu', name=f'decoder_dense_{i}')(x)
            x = layers.BatchNormalization(name=f'decoder_bn_{i}')(x)
            x = layers.Dropout(self.dropout_rate, name=f'decoder_dropout_{i}')(x)
        
        # Output layer (reconstruction)
        decoded = layers.Dense(self.input_dim, activation='linear', name='decoded')(x)
        
        # Full autoencoder
        self.model = Model(inputs=input_layer, outputs=decoded, name='autoencoder')
        
        # Encoder model (for getting encoded representations)
        self.encoder = Model(inputs=input_layer, outputs=encoded, name='encoder')
        
        # Compile
        self.model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='mse',
            metrics=['mae']
        )
        
        logger.info("Autoencoder model built successfully")
        logger.info(f"Total parameters: {self.model.count_params():,}")
        
        return self.model
    
    def train(
        self,
        X_train: np.ndarray,
        X_val: Optional[np.ndarray] = None,
        epochs: int = 100,
        batch_size: int = 32,
        patience: int = 10
    ) -> Dict[str, Any]:
        """
        Train the autoencoder.
        
        Args:
            X_train: Training data
            X_val: Validation data (optional)
            epochs: Maximum number of epochs
            batch_size: Batch size
            patience: Early stopping patience
            
        Returns:
            Training history
        """
        logger.info(f"Training autoencoder on {len(X_train)} samples")
        
        # Build model if not already built
        if self.model is None:
            self.build_model()
        
        # Scale data
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_val_scaled = self.scaler.transform(X_val) if X_val is not None else None
        
        # Callbacks
        callbacks = [
            EarlyStopping(
                monitor='val_loss' if X_val is not None else 'loss',
                patience=patience,
                restore_best_weights=True,
                verbose=1
            ),
            ModelCheckpoint(
                filepath=str(self.model_dir / 'autoencoder_best.h5'),
                monitor='val_loss' if X_val is not None else 'loss',
                save_best_only=True,
                verbose=1
            ),
            ReduceLROnPlateau(
                monitor='val_loss' if X_val is not None else 'loss',
                factor=0.5,
                patience=5,
                min_lr=1e-6,
                verbose=1
            )
        ]
        
        # Train
        self.history = self.model.fit(
            X_train_scaled, X_train_scaled,
            validation_data=(X_val_scaled, X_val_scaled) if X_val is not None else None,
            epochs=epochs,
            batch_size=batch_size,
            callbacks=callbacks,
            verbose=1
        )
        
        # Calculate threshold for anomaly detection
        train_reconstructions = self.model.predict(X_train_scaled)
        train_errors = np.mean(np.square(X_train_scaled - train_reconstructions), axis=1)
        
        # Set threshold at 95th percentile of training errors
        self.threshold = np.percentile(train_errors, 95)
        
        logger.info(f"Training complete. Anomaly threshold: {self.threshold:.6f}")
        
        return {
            'final_loss': self.history.history['loss'][-1],
            'final_val_loss': self.history.history.get('val_loss', [None])[-1],
            'threshold': self.threshold,
            'epochs_trained': len(self.history.history['loss'])
        }
    
    def predict_anomaly_scores(self, X: np.ndarray) -> np.ndarray:
        """
        Predict anomaly scores for input data.
        
        Args:
            X: Input data
            
        Returns:
            Anomaly scores (reconstruction errors)
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        # Scale data
        X_scaled = self.scaler.transform(X)
        
        # Get reconstructions
        reconstructions = self.model.predict(X_scaled, verbose=0)
        
        # Calculate reconstruction errors (anomaly scores)
        errors = np.mean(np.square(X_scaled - reconstructions), axis=1)
        
        return errors
    
    def detect_anomalies(
        self,
        X: np.ndarray,
        threshold: Optional[float] = None
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Detect anomalies in input data.
        
        Args:
            X: Input data
            threshold: Custom threshold (uses trained threshold if None)
            
        Returns:
            Tuple of (anomaly_scores, is_anomaly)
        """
        anomaly_scores = self.predict_anomaly_scores(X)
        
        threshold = threshold if threshold is not None else self.threshold
        if threshold is None:
            raise ValueError("No threshold set. Train model first or provide threshold.")
        
        is_anomaly = anomaly_scores > threshold
        
        logger.info(f"Detected {is_anomaly.sum()} anomalies out of {len(X)} samples")
        
        return anomaly_scores, is_anomaly
    
    def get_encoded_representation(self, X: np.ndarray) -> np.ndarray:
        """
        Get encoded (compressed) representation of input data.
        
        Args:
            X: Input data
            
        Returns:
            Encoded representations
        """
        if self.encoder is None:
            raise ValueError("Model not built. Call build_model() first.")
        
        X_scaled = self.scaler.transform(X)
        return self.encoder.predict(X_scaled, verbose=0)
    
    def save(self, name: str = 'autoencoder'):
        """
        Save model and scaler.
        
        Args:
            name: Model name
        """
        if self.model is None:
            raise ValueError("No model to save")
        
        # Save model
        model_path = self.model_dir / f'{name}.h5'
        self.model.save(model_path)
        logger.info(f"Model saved to {model_path}")
        
        # Save scaler
        scaler_path = self.model_dir / f'{name}_scaler.pkl'
        joblib.dump(self.scaler, scaler_path)
        logger.info(f"Scaler saved to {scaler_path}")
        
        # Save threshold
        threshold_path = self.model_dir / f'{name}_threshold.npy'
        np.save(threshold_path, self.threshold)
        logger.info(f"Threshold saved to {threshold_path}")
    
    def load(self, name: str = 'autoencoder'):
        """
        Load model and scaler.
        
        Args:
            name: Model name
        """
        # Load model
        model_path = self.model_dir / f'{name}.h5'
        self.model = keras.models.load_model(model_path)
        logger.info(f"Model loaded from {model_path}")
        
        # Rebuild encoder from loaded model
        encoded_layer = self.model.get_layer('encoded')
        self.encoder = Model(
            inputs=self.model.input,
            outputs=encoded_layer.output,
            name='encoder'
        )
        
        # Load scaler
        scaler_path = self.model_dir / f'{name}_scaler.pkl'
        self.scaler = joblib.load(scaler_path)
        logger.info(f"Scaler loaded from {scaler_path}")
        
        # Load threshold
        threshold_path = self.model_dir / f'{name}_threshold.npy'
        self.threshold = float(np.load(threshold_path))
        logger.info(f"Threshold loaded: {self.threshold:.6f}")
    
    def get_model_summary(self) -> str:
        """Get model architecture summary."""
        if self.model is None:
            return "Model not built"
        
        from io import StringIO
        stream = StringIO()
        self.model.summary(print_fn=lambda x: stream.write(x + '\n'))
        return stream.getvalue()
