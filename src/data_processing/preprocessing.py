"""
Preprocessing Pipeline for Radar Observations
Handles normalization, feature extraction, and quality assessment
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Tuple, Optional, Any
from datetime import datetime, timedelta
from dataclasses import dataclass
import logging
from scipy import signal
from scipy.spatial.distance import pdist, squareform
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler
import pyproj
from geopy.distance import geodesic

from .data_models import RadarObservation, ProcessingBatch, GPSCoordinate, DataQuality

logger = logging.getLogger(__name__)


@dataclass
class PreprocessingConfig:
    """Configuration for preprocessing pipeline"""
    # Normalization settings
    frequency_range_mhz: Tuple[float, float] = (0, 18000)
    pri_range_microseconds: Tuple[float, float] = (1, 10000)
    pulse_width_range_ns: Tuple[float, float] = (10, 100000)
    
    # Quality filtering
    min_dfq_threshold: float = 30.0
    max_time_gap_seconds: float = 300.0
    
    # Temporal windowing
    sequence_length: int = 64
    overlap_ratio: float = 0.5
    
    # Geospatial processing
    coordinate_system: str = "EPSG:4326"  # WGS84
    local_projection: str = "EPSG:3857"   # Web Mercator for local calculations


class PDWPreprocessor:
    """
    Preprocessor for Pulse Descriptor Word (PDW) data
    Handles normalization, outlier detection, and feature engineering
    """
    
    def __init__(self, config: PreprocessingConfig = None):
        self.config = config or PreprocessingConfig()
        self.scalers = {}
        self.is_fitted = False
        
        # Initialize scalers for different parameters
        self.frequency_scaler = RobustScaler()
        self.pri_scaler = RobustScaler()
        self.pulse_width_scaler = RobustScaler()
        self.angle_scaler = MinMaxScaler(feature_range=(0, 2*np.pi))  # Convert to radians
        
    def fit(self, observations: List[RadarObservation]) -> 'PDWPreprocessor':
        """Fit preprocessing parameters on training data"""
        if not observations:
            raise ValueError("Cannot fit on empty observation list")
        
        logger.info(f"Fitting PDW preprocessor on {len(observations)} observations")
        
        # Extract parameter arrays
        frequencies = np.array([obs.frequency_mhz for obs in observations]).reshape(-1, 1)
        pris = np.array([obs.pri_microseconds for obs in observations]).reshape(-1, 1)
        pulse_widths = np.array([obs.pulse_width_nanoseconds for obs in observations]).reshape(-1, 1)
        angles = np.array([obs.angle_of_arrival_degrees for obs in observations]).reshape(-1, 1)
        
        # Fit scalers
        self.frequency_scaler.fit(frequencies)
        self.pri_scaler.fit(pris)
        self.pulse_width_scaler.fit(pulse_widths)
        self.angle_scaler.fit(angles)
        
        self.is_fitted = True
        logger.info("PDW preprocessor fitting completed")
        return self
    
    def transform(self, observations: List[RadarObservation]) -> np.ndarray:
        """Transform observations to normalized feature vectors"""
        if not self.is_fitted:
            raise ValueError("Preprocessor must be fitted before transform")
        
        if not observations:
            return np.array([]).reshape(0, 7)  # 7 features expected
        
        # Extract and normalize parameters
        frequencies = np.array([obs.frequency_mhz for obs in observations]).reshape(-1, 1)
        pris = np.array([obs.pri_microseconds for obs in observations]).reshape(-1, 1)
        pulse_widths = np.array([obs.pulse_width_nanoseconds for obs in observations]).reshape(-1, 1)
        angles = np.array([obs.angle_of_arrival_degrees for obs in observations]).reshape(-1, 1)
        dfqs = np.array([obs.dfq_percentage / 100.0 for obs in observations])  # Normalize to 0-1
        
        # Normalize core parameters
        norm_frequencies = self.frequency_scaler.transform(frequencies).flatten()
        norm_pris = self.pri_scaler.transform(pris).flatten()
        norm_pulse_widths = self.pulse_width_scaler.transform(pulse_widths).flatten()
        norm_angles = self.angle_scaler.transform(angles).flatten()
        
        # Convert angles to circular features (sin, cos)
        angle_sin = np.sin(norm_angles)
        angle_cos = np.cos(norm_angles)
        
        # Combine features
        features = np.column_stack([
            norm_frequencies,
            norm_pris,
            norm_pulse_widths,
            angle_sin,
            angle_cos,
            dfqs,
            np.array([obs.receiver_position.latitude for obs in observations]),
            np.array([obs.receiver_position.longitude for obs in observations])
        ])
        
        return features
    
    def fit_transform(self, observations: List[RadarObservation]) -> np.ndarray:
        """Fit preprocessor and transform observations in one step"""
        return self.fit(observations).transform(observations)
    
    def detect_outliers(self, observations: List[RadarObservation], 
                       contamination: float = 0.1) -> List[bool]:
        """Detect outliers using Isolation Forest"""
        from sklearn.ensemble import IsolationForest
        
        if len(observations) < 10:
            return [False] * len(observations)  # Too few samples for outlier detection
        
        features = self.transform(observations)
        
        # Use Isolation Forest for outlier detection
        iso_forest = IsolationForest(contamination=contamination, random_state=42)
        outlier_labels = iso_forest.fit_predict(features)
        
        # Convert to boolean mask (True = outlier)
        is_outlier = outlier_labels == -1
        
        logger.info(f"Detected {sum(is_outlier)} outliers out of {len(observations)} observations")
        return is_outlier.tolist()


class GeospatialProcessor:
    """
    Processor for geospatial coordinates and transformations
    Handles coordinate system conversions and distance calculations
    """
    
    def __init__(self, config: PreprocessingConfig = None):
        self.config = config or PreprocessingConfig()
        
        # Initialize coordinate transformers
        self.wgs84 = pyproj.CRS(self.config.coordinate_system)
        self.local_proj = pyproj.CRS(self.config.local_projection)
        self.transformer = pyproj.Transformer.from_crs(self.wgs84, self.local_proj, always_xy=True)
        
    def to_local_coordinates(self, coordinates: List[GPSCoordinate]) -> np.ndarray:
        """Convert GPS coordinates to local projection"""
        if not coordinates:
            return np.array([]).reshape(0, 2)
        
        lons = [coord.longitude for coord in coordinates]
        lats = [coord.latitude for coord in coordinates]
        
        # Transform to local coordinates
        x_coords, y_coords = self.transformer.transform(lons, lats)
        
        return np.column_stack([x_coords, y_coords])
    
    def calculate_distances(self, coord1: GPSCoordinate, coord2: GPSCoordinate) -> float:
        """Calculate geodesic distance between two coordinates in kilometers"""
        return geodesic(
            (coord1.latitude, coord1.longitude),
            (coord2.latitude, coord2.longitude)
        ).kilometers
    
    def calculate_bearing(self, from_coord: GPSCoordinate, to_coord: GPSCoordinate) -> float:
        """Calculate bearing from one coordinate to another in degrees"""
        lat1, lon1 = np.radians(from_coord.latitude), np.radians(from_coord.longitude)
        lat2, lon2 = np.radians(to_coord.latitude), np.radians(to_coord.longitude)
        
        dlon = lon2 - lon1
        
        y = np.sin(dlon) * np.cos(lat2)
        x = np.cos(lat1) * np.sin(lat2) - np.sin(lat1) * np.cos(lat2) * np.cos(dlon)
        
        bearing = np.degrees(np.arctan2(y, x))
        return (bearing + 360) % 360  # Normalize to 0-360 degrees
    
    def create_local_tangent_plane(self, center_coord: GPSCoordinate, 
                                  coordinates: List[GPSCoordinate]) -> np.ndarray:
        """Create local tangent plane centered at given coordinate"""
        # Calculate distances and bearings relative to center
        local_coords = []
        
        for coord in coordinates:
            distance_km = self.calculate_distances(center_coord, coord)
            bearing_deg = self.calculate_bearing(center_coord, coord)
            bearing_rad = np.radians(bearing_deg)
            
            # Convert to local Cartesian coordinates
            x = distance_km * np.sin(bearing_rad)
            y = distance_km * np.cos(bearing_rad)
            
            local_coords.append([x, y])
        
        return np.array(local_coords)


class QualityAssessment:
    """
    Quality assessment for radar observations
    Evaluates data quality and provides filtering recommendations
    """
    
    def __init__(self, config: PreprocessingConfig = None):
        self.config = config or PreprocessingConfig()
    
    def assess_observation_quality(self, observation: RadarObservation) -> Dict[str, Any]:
        """Comprehensive quality assessment for single observation"""
        quality_metrics = {
            'dfq_score': observation.dfq_percentage / 100.0,
            'parameter_validity': self._check_parameter_validity(observation),
            'temporal_consistency': True,  # Will be assessed in batch context
            'overall_quality': observation.data_quality.value
        }
        
        # Calculate composite quality score
        validity_score = 1.0 if quality_metrics['parameter_validity'] else 0.0
        composite_score = (
            0.6 * quality_metrics['dfq_score'] +
            0.4 * validity_score
        )
        
        quality_metrics['composite_score'] = composite_score
        quality_metrics['recommended_use'] = composite_score >= 0.5
        
        return quality_metrics
    
    def assess_batch_quality(self, batch: ProcessingBatch) -> Dict[str, Any]:
        """Assess quality of entire observation batch"""
        if not batch.observations:
            return {'error': 'Empty batch'}
        
        # Individual observation assessments
        individual_assessments = [
            self.assess_observation_quality(obs) for obs in batch.observations
        ]
        
        # Batch-level metrics
        composite_scores = [assess['composite_score'] for assess in individual_assessments]
        dfq_scores = [assess['dfq_score'] for assess in individual_assessments]
        
        # Temporal consistency assessment
        temporal_gaps = self._assess_temporal_consistency(batch.observations)
        
        # Spatial distribution assessment
        spatial_distribution = self._assess_spatial_distribution(batch.observations)
        
        batch_quality = {
            'total_observations': len(batch.observations),
            'average_composite_score': np.mean(composite_scores),
            'average_dfq': np.mean(dfq_scores),
            'quality_distribution': dict(batch.quality_distribution),
            'temporal_gaps': temporal_gaps,
            'spatial_distribution': spatial_distribution,
            'recommended_observations': sum(1 for assess in individual_assessments 
                                          if assess['recommended_use']),
            'batch_usability': np.mean(composite_scores) >= 0.5
        }
        
        return batch_quality
    
    def _check_parameter_validity(self, observation: RadarObservation) -> bool:
        """Check if observation parameters are within valid ranges"""
        try:
            # Check frequency range
            if not (self.config.frequency_range_mhz[0] <= observation.frequency_mhz <= 
                   self.config.frequency_range_mhz[1]):
                return False
            
            # Check PRI range
            if not (self.config.pri_range_microseconds[0] <= observation.pri_microseconds <= 
                   self.config.pri_range_microseconds[1]):
                return False
            
            # Check pulse width range
            if not (self.config.pulse_width_range_ns[0] <= observation.pulse_width_nanoseconds <= 
                   self.config.pulse_width_range_ns[1]):
                return False
            
            # Check DFQ threshold
            if observation.dfq_percentage < self.config.min_dfq_threshold:
                return False
            
            return True
            
        except Exception as e:
            logger.warning(f"Parameter validity check failed: {e}")
            return False
    
    def _assess_temporal_consistency(self, observations: List[RadarObservation]) -> Dict[str, Any]:
        """Assess temporal consistency of observations"""
        if len(observations) < 2:
            return {'gaps': [], 'max_gap_seconds': 0, 'consistent': True}
        
        # Sort by timestamp
        sorted_obs = sorted(observations, key=lambda x: x.timestamp)
        
        # Calculate time gaps
        gaps = []
        for i in range(1, len(sorted_obs)):
            gap = (sorted_obs[i].timestamp - sorted_obs[i-1].timestamp).total_seconds()
            gaps.append(gap)
        
        max_gap = max(gaps) if gaps else 0
        consistent = max_gap <= self.config.max_time_gap_seconds
        
        return {
            'gaps': gaps,
            'max_gap_seconds': max_gap,
            'average_gap_seconds': np.mean(gaps) if gaps else 0,
            'consistent': consistent
        }
    
    def _assess_spatial_distribution(self, observations: List[RadarObservation]) -> Dict[str, Any]:
        """Assess spatial distribution of receiver positions"""
        if len(observations) < 2:
            return {'distribution': 'insufficient_data', 'coverage_km': 0}
        
        # Extract receiver positions
        positions = [obs.receiver_position for obs in observations]
        
        # Calculate pairwise distances
        distances = []
        for i in range(len(positions)):
            for j in range(i+1, len(positions)):
                dist = geodesic(
                    (positions[i].latitude, positions[i].longitude),
                    (positions[j].latitude, positions[j].longitude)
                ).kilometers
                distances.append(dist)
        
        if not distances:
            return {'distribution': 'single_point', 'coverage_km': 0}
        
        max_distance = max(distances)
        avg_distance = np.mean(distances)
        
        # Assess distribution quality
        if max_distance < 1:
            distribution = 'clustered'
        elif max_distance < 50:
            distribution = 'local'
        elif max_distance < 200:
            distribution = 'regional'
        else:
            distribution = 'wide_area'
        
        return {
            'distribution': distribution,
            'coverage_km': max_distance,
            'average_separation_km': avg_distance,
            'num_unique_positions': len(set((pos.latitude, pos.longitude) for pos in positions))
        }
