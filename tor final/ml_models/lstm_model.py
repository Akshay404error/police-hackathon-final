"""
KANDARI - LSTM for Temporal Pattern Learning
Learn temporal patterns in TOR node activity over time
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


class TORLSTM:
    """
    LSTM model for learning temporal patterns in TOR network activity.
    
    Analyzes time-series data to:
    - Predict future relay behavior
    - Detect temporal anomalies
    - Identify unusual activity patterns
    
    IMPORTANT: This model analyzes PATTERNS, not identities.
    It cannot and does not attempt to deanonymize TOR users.
    """
    
    def __init__(
        self,
        input_dim: int,
        sequence_length: int = 24,
        lstm_units: List[int] = [64, 32],
        dense_units: List[int] = [32],
        dropout_rate: float = 0.2,
        model_dir: str = 'models'
    ):
        """
        Initialize LSTM model.
        
        Args:
            input_dim: Number of features per timestep
            sequence_length: Number of timesteps in sequence
            lstm_units: List of LSTM layer units
            dense_units: List of dense layer units
            dropout_rate: Dropout rate for regularization
            model_dir: Directory to save models
        """
        self.input_dim = input_dim
        self.sequence_length = sequence_length
        self.lstm_units = lstm_units
        self.dense_units = dense_units
        self.dropout_rate = dropout_rate
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
        self.model = None
        self.scaler = StandardScaler()
        self.history = None
        
        logger.info(f"LSTM initialized (input_dim={input_dim}, sequence_length={sequence_length})")
    
    def build_model(self, output_dim: Optional[int] = None):
        """
        Build LSTM architecture.
        
        Args:
            output_dim: Output dimension (defaults to input_dim for autoregressive)
        """
        if output_dim is None:
            output_dim = self.input_dim
        
        # Input layer
        input_layer = layers.Input(
            shape=(self.sequence_length, self.input_dim),
            name='input'
        )
        
        # LSTM layers
        x = input_layer
        for i, units in enumerate(self.lstm_units):
            return_sequences = i < len(self.lstm_units) - 1
            x = layers.LSTM(
                units,
                return_sequences=return_sequences,
                dropout=self.dropout_rate,
                recurrent_dropout=self.dropout_rate,
                name=f'lstm_{i}'
            )(x)
            x = layers.BatchNormalization(name=f'lstm_bn_{i}')(x)
        
        # Dense layers
        for i, units in enumerate(self.dense_units):
            x = layers.Dense(units, activation='relu', name=f'dense_{i}')(x)
            x = layers.BatchNormalization(name=f'dense_bn_{i}')(x)
            x = layers.Dropout(self.dropout_rate, name=f'dense_dropout_{i}')(x)
        
        # Output layer
        output = layers.Dense(output_dim, activation='linear', name='output')(x)
        
        # Build model
        self.model = Model(inputs=input_layer, outputs=output, name='lstm_model')
        
        # Compile
        self.model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='mse',
            metrics=['mae', 'mape']
        )
        
        logger.info("LSTM model built successfully")
        logger.info(f"Total parameters: {self.model.count_params():,}")
        
        return self.model
    
    def create_sequences(
        self,
        data: np.ndarray,
        target_offset: int = 1
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Create sequences for LSTM training.
        
        Args:
            data: Time-series data (samples, features)
            target_offset: Offset for target (1 = predict next timestep)
            
        Returns:
            Tuple of (X_sequences, y_targets)
        """
        X, y = [], []
        
        for i in range(len(data) - self.sequence_length - target_offset + 1):
            # Input sequence
            X.append(data[i:i + self.sequence_length])
            # Target (next timestep or future)
            y.append(data[i + self.sequence_length + target_offset - 1])
        
        return np.array(X), np.array(y)
    
    def train(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: Optional[np.ndarray] = None,
        y_val: Optional[np.ndarray] = None,
        epochs: int = 100,
        batch_size: int = 32,
        patience: int = 10
    ) -> Dict[str, Any]:
        """
        Train the LSTM model.
        
        Args:
            X_train: Training sequences (samples, sequence_length, features)
            y_train: Training targets (samples, features)
            X_val: Validation sequences
            y_val: Validation targets
            epochs: Maximum number of epochs
            batch_size: Batch size
            patience: Early stopping patience
            
        Returns:
            Training history
        """
        logger.info(f"Training LSTM on {len(X_train)} sequences")
        
        # Build model if not already built
        if self.model is None:
            output_dim = y_train.shape[1] if len(y_train.shape) > 1 else 1
            self.build_model(output_dim=output_dim)
        
        # Scale data
        # Reshape for scaling
        n_samples, n_steps, n_features = X_train.shape
        X_train_reshaped = X_train.reshape(-1, n_features)
        X_train_scaled = self.scaler.fit_transform(X_train_reshaped)
        X_train_scaled = X_train_scaled.reshape(n_samples, n_steps, n_features)
        
        y_train_scaled = self.scaler.transform(y_train)
        
        if X_val is not None:
            n_val_samples, _, _ = X_val.shape
            X_val_reshaped = X_val.reshape(-1, n_features)
            X_val_scaled = self.scaler.transform(X_val_reshaped)
            X_val_scaled = X_val_scaled.reshape(n_val_samples, n_steps, n_features)
            y_val_scaled = self.scaler.transform(y_val)
        else:
            X_val_scaled = None
            y_val_scaled = None
        
        # Callbacks
        callbacks = [
            EarlyStopping(
                monitor='val_loss' if X_val is not None else 'loss',
                patience=patience,
                restore_best_weights=True,
                verbose=1
            ),
            ModelCheckpoint(
                filepath=str(self.model_dir / 'lstm_best.h5'),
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
            X_train_scaled, y_train_scaled,
            validation_data=(X_val_scaled, y_val_scaled) if X_val is not None else None,
            epochs=epochs,
            batch_size=batch_size,
            callbacks=callbacks,
            verbose=1
        )
        
        logger.info("Training complete")
        
        return {
            'final_loss': self.history.history['loss'][-1],
            'final_val_loss': self.history.history.get('val_loss', [None])[-1],
            'final_mae': self.history.history['mae'][-1],
            'epochs_trained': len(self.history.history['loss'])
        }
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Predict future values.
        
        Args:
            X: Input sequences (samples, sequence_length, features)
            
        Returns:
            Predictions
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        # Scale data
        n_samples, n_steps, n_features = X.shape
        X_reshaped = X.reshape(-1, n_features)
        X_scaled = self.scaler.transform(X_reshaped)
        X_scaled = X_scaled.reshape(n_samples, n_steps, n_features)
        
        # Predict
        predictions_scaled = self.model.predict(X_scaled, verbose=0)
        
        # Inverse transform
        predictions = self.scaler.inverse_transform(predictions_scaled)
        
        return predictions
    
    def predict_anomaly_scores(
        self,
        X: np.ndarray,
        y_true: np.ndarray
    ) -> np.ndarray:
        """
        Calculate anomaly scores based on prediction error.
        
        Args:
            X: Input sequences
            y_true: True values
            
        Returns:
            Anomaly scores (prediction errors)
        """
        predictions = self.predict(X)
        
        # Calculate prediction errors
        errors = np.mean(np.square(y_true - predictions), axis=1)
        
        return errors
    
    def predict_sequence(
        self,
        initial_sequence: np.ndarray,
        n_steps: int
    ) -> np.ndarray:
        """
        Predict multiple future timesteps.
        
        Args:
            initial_sequence: Initial sequence (sequence_length, features)
            n_steps: Number of steps to predict
            
        Returns:
            Predicted sequence (n_steps, features)
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        predictions = []
        current_sequence = initial_sequence.copy()
        
        for _ in range(n_steps):
            # Predict next step
            next_pred = self.predict(current_sequence.reshape(1, self.sequence_length, -1))
            predictions.append(next_pred[0])
            
            # Update sequence (sliding window)
            current_sequence = np.vstack([current_sequence[1:], next_pred[0]])
        
        return np.array(predictions)
    
    def save(self, name: str = 'lstm'):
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
    
    def load(self, name: str = 'lstm'):
        """
        Load model and scaler.
        
        Args:
            name: Model name
        """
        # Load model
        model_path = self.model_dir / f'{name}.h5'
        self.model = keras.models.load_model(model_path)
        logger.info(f"Model loaded from {model_path}")
        
        # Load scaler
        scaler_path = self.model_dir / f'{name}_scaler.pkl'
        self.scaler = joblib.load(scaler_path)
        logger.info(f"Scaler loaded from {scaler_path}")
    
    def get_model_summary(self) -> str:
        """Get model architecture summary."""
        if self.model is None:
            return "Model not built"
        
        from io import StringIO
        stream = StringIO()
        self.model.summary(print_fn=lambda x: stream.write(x + '\n'))
        return stream.getvalue()
