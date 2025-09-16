"""
Data Validation Framework for Radar Observations
Provides comprehensive validation, schema checking, and quality control
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional, Tuple, Union
from datetime import datetime, timedelta
import logging
from dataclasses import dataclass
import json
import jsonschema
from enum import Enum

from .data_models import RadarObservation, ProcessingBatch, DataQuality, GPSCoordinate

logger = logging.getLogger(__name__)


class ValidationLevel(Enum):
    """Validation strictness levels"""
    STRICT = "STRICT"      # Fail on any validation error
    MODERATE = "MODERATE"  # Allow minor issues with warnings
    PERMISSIVE = "PERMISSIVE"  # Only fail on critical errors


@dataclass
class ValidationResult:
    """Result of validation process"""
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    quality_score: float  # 0-1 score
    recommendations: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'is_valid': self.is_valid,
            'errors': self.errors,
            'warnings': self.warnings,
            'quality_score': self.quality_score,
            'recommendations': self.recommendations
        }


class SchemaValidator:
    """
    JSON Schema validator for radar observation data
    Ensures data structure compliance and type safety
    """
    
    def __init__(self):
        self.radar_observation_schema = {
            "type": "object",
            "required": [
                "frequency_mhz", "pri_microseconds", "pulse_width_nanoseconds",
                "timestamp", "angle_of_arrival_degrees", "dfq_percentage",
                "receiver_position", "receiver_id"
            ],
            "properties": {
                "frequency_mhz": {
                    "type": "number",
                    "minimum": 0.1,
                    "maximum": 50000
                },
                "pri_microseconds": {
                    "type": "number",
                    "minimum": 0.1,
                    "maximum": 100000
                },
                "pulse_width_nanoseconds": {
                    "type": "number",
                    "minimum": 1,
                    "maximum": 1000000
                },
                "timestamp": {
                    "type": "string",
                    "format": "date-time"
                },
                "angle_of_arrival_degrees": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 360
                },
                "dfq_percentage": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 100
                },
                "receiver_position": {
                    "type": "object",
                    "required": ["latitude", "longitude"],
                    "properties": {
                        "latitude": {
                            "type": "number",
                            "minimum": -90,
                            "maximum": 90
                        },
                        "longitude": {
                            "type": "number",
                            "minimum": -180,
                            "maximum": 180
                        },
                        "altitude": {
                            "type": ["number", "null"],
                            "minimum": -1000,
                            "maximum": 50000
                        }
                    }
                },
                "receiver_id": {
                    "type": "string",
                    "minLength": 1,
                    "maxLength": 50
                }
            }
        }
    
    def validate_observation_dict(self, obs_dict: Dict[str, Any]) -> ValidationResult:
        """Validate observation dictionary against schema"""
        errors = []
        warnings = []
        
        try:
            jsonschema.validate(obs_dict, self.radar_observation_schema)
        except jsonschema.ValidationError as e:
            errors.append(f"Schema validation error: {e.message}")
        except jsonschema.SchemaError as e:
            errors.append(f"Schema error: {e.message}")
        
        # Additional semantic validations
        if 'timestamp' in obs_dict:
            try:
                timestamp = datetime.fromisoformat(obs_dict['timestamp'].replace('Z', '+00:00'))
                # Check if timestamp is reasonable (not too far in past/future)
                now = datetime.now()
                if abs((timestamp - now).total_seconds()) > 86400 * 365:  # 1 year
                    warnings.append("Timestamp is more than 1 year from current time")
            except ValueError:
                errors.append("Invalid timestamp format")
        
        # Check for reasonable parameter relationships
        if 'pri_microseconds' in obs_dict and 'pulse_width_nanoseconds' in obs_dict:
            pri_ns = obs_dict['pri_microseconds'] * 1000
            pw_ns = obs_dict['pulse_width_nanoseconds']
            if pw_ns >= pri_ns:
                errors.append("Pulse width cannot be greater than or equal to PRI")
        
        is_valid = len(errors) == 0
        quality_score = max(0, 1.0 - len(errors) * 0.3 - len(warnings) * 0.1)
        
        recommendations = []
        if warnings:
            recommendations.append("Review warnings and consider data quality improvements")
        if not is_valid:
            recommendations.append("Fix validation errors before processing")
        
        return ValidationResult(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings,
            quality_score=quality_score,
            recommendations=recommendations
        )


class DataValidator:
    """
    Comprehensive data validator for radar observations
    Performs statistical, temporal, and domain-specific validations
    """
    
    def __init__(self, validation_level: ValidationLevel = ValidationLevel.MODERATE):
        self.validation_level = validation_level
        self.schema_validator = SchemaValidator()
        
        # Statistical thresholds
        self.frequency_outlier_threshold = 3.0  # Standard deviations
        self.pri_outlier_threshold = 3.0
        self.temporal_gap_threshold = 300.0  # seconds
        
    def validate_observation(self, observation: RadarObservation) -> ValidationResult:
        """Validate single radar observation"""
        errors = []
        warnings = []
        
        # Basic parameter validation
        try:
            self._validate_basic_parameters(observation, errors, warnings)
        except Exception as e:
            errors.append(f"Basic parameter validation failed: {str(e)}")
        
        # Temporal validation
        try:
            self._validate_temporal_aspects(observation, errors, warnings)
        except Exception as e:
            errors.append(f"Temporal validation failed: {str(e)}")
        
        # Geospatial validation
        try:
            self._validate_geospatial_aspects(observation, errors, warnings)
        except Exception as e:
            errors.append(f"Geospatial validation failed: {str(e)}")
        
        # Quality assessment
        quality_score = self._calculate_quality_score(observation, errors, warnings)
        
        # Determine validity based on validation level
        is_valid = self._determine_validity(errors, warnings)
        
        recommendations = self._generate_recommendations(observation, errors, warnings)
        
        return ValidationResult(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings,
            quality_score=quality_score,
            recommendations=recommendations
        )
    
    def validate_batch(self, batch: ProcessingBatch) -> ValidationResult:
        """Validate batch of observations with cross-observation checks"""
        errors = []
        warnings = []
        
        if not batch.observations:
            errors.append("Empty batch provided")
            return ValidationResult(False, errors, warnings, 0.0, ["Provide non-empty batch"])
        
        # Validate individual observations
        individual_results = []
        for i, obs in enumerate(batch.observations):
            result = self.validate_observation(obs)
            individual_results.append(result)
            
            if not result.is_valid:
                errors.extend([f"Observation {i}: {error}" for error in result.errors])
            warnings.extend([f"Observation {i}: {warning}" for warning in result.warnings])
        
        # Cross-observation validations
        try:
            self._validate_batch_consistency(batch, errors, warnings)
        except Exception as e:
            errors.append(f"Batch consistency validation failed: {str(e)}")
        
        # Batch-level quality assessment
        individual_scores = [result.quality_score for result in individual_results]
        batch_quality_score = np.mean(individual_scores) if individual_scores else 0.0
        
        # Adjust for batch-level issues
        if len(batch.observations) < 3:
            warnings.append("Batch has very few observations for reliable processing")
            batch_quality_score *= 0.8
        
        is_valid = self._determine_validity(errors, warnings)
        recommendations = self._generate_batch_recommendations(batch, errors, warnings)
        
        return ValidationResult(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings,
            quality_score=batch_quality_score,
            recommendations=recommendations
        )
    
    def _validate_basic_parameters(self, obs: RadarObservation, errors: List[str], warnings: List[str]):
        """Validate basic radar parameters"""
        # Frequency validation
        if obs.frequency_mhz <= 0:
            errors.append("Frequency must be positive")
        elif obs.frequency_mhz > 18000:  # Typical radar frequency limit
            warnings.append("Frequency is unusually high for typical radar systems")
        
        # PRI validation
        if obs.pri_microseconds <= 0:
            errors.append("PRI must be positive")
        elif obs.pri_microseconds > 10000:  # Very long PRI
            warnings.append("PRI is unusually long")
        
        # Pulse width validation
        if obs.pulse_width_nanoseconds <= 0:
            errors.append("Pulse width must be positive")
        elif obs.pulse_width_nanoseconds >= obs.pri_microseconds * 1000:
            errors.append("Pulse width cannot exceed PRI")
        
        # DFQ validation
        if not (0 <= obs.dfq_percentage <= 100):
            errors.append("DFQ must be between 0 and 100")
        elif obs.dfq_percentage < 30:
            warnings.append("Low DFQ may indicate poor measurement quality")
        
        # AoA validation
        if not (0 <= obs.angle_of_arrival_degrees < 360):
            errors.append("Angle of arrival must be between 0 and 360 degrees")
    
    def _validate_temporal_aspects(self, obs: RadarObservation, errors: List[str], warnings: List[str]):
        """Validate temporal aspects of observation"""
        now = datetime.now()
        time_diff = abs((obs.timestamp - now).total_seconds())
        
        # Check if timestamp is reasonable
        if time_diff > 86400 * 7:  # More than a week
            warnings.append("Observation timestamp is more than a week old/future")
        
        # Check for microsecond precision (important for radar timing)
        if obs.timestamp.microsecond == 0:
            warnings.append("Timestamp lacks microsecond precision")
    
    def _validate_geospatial_aspects(self, obs: RadarObservation, errors: List[str], warnings: List[str]):
        """Validate geospatial aspects of observation"""
        pos = obs.receiver_position
        
        # Basic coordinate validation (already done in GPSCoordinate)
        # Additional checks for reasonable aircraft positions
        if pos.altitude is not None:
            if pos.altitude < 0:
                warnings.append("Negative altitude may indicate ground-based receiver")
            elif pos.altitude > 20000:  # 20km altitude
                warnings.append("Very high altitude for typical aircraft")
        
        # Check for common coordinate errors
        if pos.latitude == 0 and pos.longitude == 0:
            errors.append("Coordinates appear to be null island (0,0)")
        
        # Check for reasonable precision
        lat_precision = len(str(pos.latitude).split('.')[-1]) if '.' in str(pos.latitude) else 0
        lon_precision = len(str(pos.longitude).split('.')[-1]) if '.' in str(pos.longitude) else 0
        
        if lat_precision < 4 or lon_precision < 4:
            warnings.append("Low coordinate precision may affect triangulation accuracy")
    
    def _validate_batch_consistency(self, batch: ProcessingBatch, errors: List[str], warnings: List[str]):
        """Validate consistency across batch observations"""
        observations = batch.observations
        
        # Check temporal ordering and gaps
        timestamps = [obs.timestamp for obs in observations]
        sorted_timestamps = sorted(timestamps)
        
        # Check for large temporal gaps
        for i in range(1, len(sorted_timestamps)):
            gap = (sorted_timestamps[i] - sorted_timestamps[i-1]).total_seconds()
            if gap > self.temporal_gap_threshold:
                warnings.append(f"Large temporal gap detected: {gap:.1f} seconds")
        
        # Check for duplicate timestamps
        if len(set(timestamps)) != len(timestamps):
            warnings.append("Duplicate timestamps detected in batch")
        
        # Check receiver diversity
        receiver_ids = set(obs.receiver_id for obs in observations)
        if len(receiver_ids) == 1:
            warnings.append("All observations from single receiver - triangulation may be poor")
        
        # Check parameter consistency
        frequencies = [obs.frequency_mhz for obs in observations]
        if len(set(frequencies)) == 1:
            warnings.append("All observations have identical frequency - may be single emitter")
        
        # Statistical outlier detection
        self._detect_statistical_outliers(observations, warnings)
    
    def _detect_statistical_outliers(self, observations: List[RadarObservation], warnings: List[str]):
        """Detect statistical outliers in batch"""
        if len(observations) < 5:
            return  # Too few observations for meaningful statistics
        
        # Extract parameters
        frequencies = np.array([obs.frequency_mhz for obs in observations])
        pris = np.array([obs.pri_microseconds for obs in observations])
        
        # Z-score based outlier detection
        freq_z_scores = np.abs((frequencies - np.mean(frequencies)) / np.std(frequencies))
        pri_z_scores = np.abs((pris - np.mean(pris)) / np.std(pris))
        
        freq_outliers = np.sum(freq_z_scores > self.frequency_outlier_threshold)
        pri_outliers = np.sum(pri_z_scores > self.pri_outlier_threshold)
        
        if freq_outliers > 0:
            warnings.append(f"{freq_outliers} frequency outliers detected")
        if pri_outliers > 0:
            warnings.append(f"{pri_outliers} PRI outliers detected")
    
    def _calculate_quality_score(self, obs: RadarObservation, errors: List[str], warnings: List[str]) -> float:
        """Calculate overall quality score for observation"""
        base_score = 1.0
        
        # Penalize errors heavily
        base_score -= len(errors) * 0.3
        
        # Penalize warnings moderately
        base_score -= len(warnings) * 0.1
        
        # Factor in DFQ
        dfq_factor = obs.dfq_percentage / 100.0
        base_score *= (0.5 + 0.5 * dfq_factor)  # Weight DFQ contribution
        
        return max(0.0, min(1.0, base_score))
    
    def _determine_validity(self, errors: List[str], warnings: List[str]) -> bool:
        """Determine if data is valid based on validation level"""
        if self.validation_level == ValidationLevel.STRICT:
            return len(errors) == 0 and len(warnings) == 0
        elif self.validation_level == ValidationLevel.MODERATE:
            return len(errors) == 0
        else:  # PERMISSIVE
            # Only fail on critical errors
            critical_keywords = ['must be positive', 'cannot exceed', 'invalid', 'failed']
            critical_errors = [e for e in errors if any(kw in e.lower() for kw in critical_keywords)]
            return len(critical_errors) == 0
    
    def _generate_recommendations(self, obs: RadarObservation, errors: List[str], warnings: List[str]) -> List[str]:
        """Generate recommendations for improving data quality"""
        recommendations = []
        
        if errors:
            recommendations.append("Fix validation errors before processing")
        
        if obs.dfq_percentage < 50:
            recommendations.append("Consider filtering out low DFQ observations")
        
        if warnings:
            recommendations.append("Review warnings and consider data quality improvements")
        
        if obs.receiver_position.altitude is None:
            recommendations.append("Include altitude information for better triangulation")
        
        return recommendations
    
    def _generate_batch_recommendations(self, batch: ProcessingBatch, errors: List[str], warnings: List[str]) -> List[str]:
        """Generate recommendations for batch processing"""
        recommendations = []
        
        if len(batch.observations) < 5:
            recommendations.append("Increase batch size for better statistical analysis")
        
        receiver_ids = set(obs.receiver_id for obs in batch.observations)
        if len(receiver_ids) < 3:
            recommendations.append("Use observations from multiple receivers for better triangulation")
        
        if batch.average_dfq < 60:
            recommendations.append("Consider filtering batch to include only high-quality observations")
        
        if errors:
            recommendations.append("Address validation errors before batch processing")
        
        return recommendations


class QualityChecker:
    """
    Advanced quality checking with domain-specific radar knowledge
    """
    
    def __init__(self):
        self.known_radar_bands = {
            'L': (1000, 2000),
            'S': (2000, 4000),
            'C': (4000, 8000),
            'X': (8000, 12000),
            'Ku': (12000, 18000)
        }
    
    def check_radar_band_consistency(self, observations: List[RadarObservation]) -> Dict[str, Any]:
        """Check if observations are consistent with known radar bands"""
        band_distribution = {}
        
        for obs in observations:
            freq = obs.frequency_mhz
            band = 'Unknown'
            
            for band_name, (min_freq, max_freq) in self.known_radar_bands.items():
                if min_freq <= freq < max_freq:
                    band = band_name
                    break
            
            band_distribution[band] = band_distribution.get(band, 0) + 1
        
        return {
            'band_distribution': band_distribution,
            'dominant_band': max(band_distribution.items(), key=lambda x: x[1])[0],
            'band_diversity': len(band_distribution)
        }
    
    def assess_triangulation_geometry(self, observations: List[RadarObservation]) -> Dict[str, Any]:
        """Assess geometric quality for triangulation"""
        if len(observations) < 2:
            return {'quality': 'insufficient', 'gdop_estimate': float('inf')}
        
        # Extract receiver positions
        positions = [(obs.receiver_position.latitude, obs.receiver_position.longitude) 
                    for obs in observations]
        
        # Calculate approximate GDOP based on receiver geometry
        # This is a simplified calculation
        unique_positions = list(set(positions))
        
        if len(unique_positions) < 2:
            return {'quality': 'poor', 'gdop_estimate': 10.0, 'reason': 'collocated_receivers'}
        
        # Calculate angular separation
        if len(unique_positions) == 2:
            quality = 'fair'
            gdop_estimate = 2.0
        elif len(unique_positions) >= 3:
            # For 3+ receivers, assess angular distribution
            quality = 'good'
            gdop_estimate = 1.5
        
        return {
            'quality': quality,
            'gdop_estimate': gdop_estimate,
            'unique_receivers': len(unique_positions),
            'total_observations': len(observations)
        }
