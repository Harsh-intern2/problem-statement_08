"""
Data Models for Emitter Location Enhancement System
Defines core data structures for radar observations and processing results
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime
import numpy as np
from enum import Enum


class EmitterType(Enum):
    """Enumeration of known emitter types"""
    UNKNOWN = "UNKNOWN"
    SURVEILLANCE = "SURVEILLANCE"
    TRACKING = "TRACKING"
    FIRE_CONTROL = "FIRE_CONTROL"
    NAVIGATION = "NAVIGATION"
    COMMUNICATION = "COMMUNICATION"


class DataQuality(Enum):
    """Data quality assessment levels"""
    EXCELLENT = "EXCELLENT"  # DFQ > 90%
    GOOD = "GOOD"           # DFQ 70-90%
    FAIR = "FAIR"           # DFQ 50-70%
    POOR = "POOR"           # DFQ < 50%
    INVALID = "INVALID"     # Failed validation


@dataclass
class GPSCoordinate:
    """GPS coordinate with uncertainty bounds"""
    latitude: float
    longitude: float
    altitude: Optional[float] = None
    accuracy_meters: Optional[float] = None
    timestamp: Optional[datetime] = None
    
    def __post_init__(self):
        """Validate GPS coordinates"""
        if not (-90 <= self.latitude <= 90):
            raise ValueError(f"Invalid latitude: {self.latitude}")
        if not (-180 <= self.longitude <= 180):
            raise ValueError(f"Invalid longitude: {self.longitude}")


@dataclass
class RadarObservation:
    """
    Single radar observation containing PDW data and metadata
    Represents one pulse detection from an aircraft receiver
    """
    # Core PDW parameters
    frequency_mhz: float                    # Carrier frequency in MHz
    pri_microseconds: float                 # Pulse Repetition Interval in μs
    pulse_width_nanoseconds: float          # Pulse width in nanoseconds
    timestamp: datetime                     # Precise observation time
    
    # Direction finding data
    angle_of_arrival_degrees: float         # AoA in degrees (0-360)
    dfq_percentage: float                   # Direction Finding Quality (0-100)
    
    # Receiver position and metadata
    receiver_position: GPSCoordinate        # Aircraft GPS position
    receiver_id: str                        # Unique receiver identifier
    
    # Optional enhanced parameters
    amplitude_dbm: Optional[float] = None   # Signal amplitude in dBm
    bandwidth_mhz: Optional[float] = None   # Signal bandwidth
    modulation_type: Optional[str] = None   # Detected modulation
    
    # Processing metadata
    observation_id: str = field(default_factory=lambda: f"obs_{datetime.now().timestamp()}")
    data_quality: DataQuality = field(init=False)
    
    def __post_init__(self):
        """Validate observation data and assess quality"""
        self._validate_parameters()
        self.data_quality = self._assess_quality()
    
    def _validate_parameters(self):
        """Validate radar observation parameters"""
        if not (0 < self.frequency_mhz < 50000):  # Reasonable frequency range
            raise ValueError(f"Invalid frequency: {self.frequency_mhz} MHz")
        
        if not (0 < self.pri_microseconds < 100000):  # PRI range
            raise ValueError(f"Invalid PRI: {self.pri_microseconds} μs")
        
        if not (0 < self.pulse_width_nanoseconds < 1000000):  # Pulse width range
            raise ValueError(f"Invalid pulse width: {self.pulse_width_nanoseconds} ns")
        
        if not (0 <= self.angle_of_arrival_degrees < 360):
            raise ValueError(f"Invalid AoA: {self.angle_of_arrival_degrees}°")
        
        if not (0 <= self.dfq_percentage <= 100):
            raise ValueError(f"Invalid DFQ: {self.dfq_percentage}%")
    
    def _assess_quality(self) -> DataQuality:
        """Assess overall data quality based on DFQ and parameter validity"""
        if self.dfq_percentage >= 90:
            return DataQuality.EXCELLENT
        elif self.dfq_percentage >= 70:
            return DataQuality.GOOD
        elif self.dfq_percentage >= 50:
            return DataQuality.FAIR
        else:
            return DataQuality.POOR
    
    def to_feature_vector(self) -> np.ndarray:
        """Convert observation to normalized feature vector"""
        return np.array([
            self.frequency_mhz,
            self.pri_microseconds,
            self.pulse_width_nanoseconds,
            self.angle_of_arrival_degrees,
            self.dfq_percentage,
            self.receiver_position.latitude,
            self.receiver_position.longitude
        ])


@dataclass
class EmitterSignature:
    """
    Emitter signature containing characteristic parameters
    Used for emitter identification and clustering
    """
    emitter_id: str
    emitter_type: EmitterType = EmitterType.UNKNOWN
    
    # Statistical parameters
    frequency_stats: Dict[str, float] = field(default_factory=dict)  # mean, std, min, max
    pri_stats: Dict[str, float] = field(default_factory=dict)
    pulse_width_stats: Dict[str, float] = field(default_factory=dict)
    
    # Operational patterns
    temporal_patterns: List[float] = field(default_factory=list)
    frequency_agility: bool = False
    pri_stagger: bool = False
    
    # Confidence metrics
    signature_confidence: float = 0.0
    observation_count: int = 0
    last_updated: datetime = field(default_factory=datetime.now)
    
    def update_signature(self, observations: List[RadarObservation]):
        """Update signature statistics with new observations"""
        if not observations:
            return
        
        frequencies = [obs.frequency_mhz for obs in observations]
        pris = [obs.pri_microseconds for obs in observations]
        pulse_widths = [obs.pulse_width_nanoseconds for obs in observations]
        
        self.frequency_stats = {
            'mean': np.mean(frequencies),
            'std': np.std(frequencies),
            'min': np.min(frequencies),
            'max': np.max(frequencies)
        }
        
        self.pri_stats = {
            'mean': np.mean(pris),
            'std': np.std(pris),
            'min': np.min(pris),
            'max': np.max(pris)
        }
        
        self.pulse_width_stats = {
            'mean': np.mean(pulse_widths),
            'std': np.std(pulse_widths),
            'min': np.min(pulse_widths),
            'max': np.max(pulse_widths)
        }
        
        # Detect agility patterns
        self.frequency_agility = self.frequency_stats['std'] > 0.1 * self.frequency_stats['mean']
        self.pri_stagger = self.pri_stats['std'] > 0.05 * self.pri_stats['mean']
        
        self.observation_count = len(observations)
        self.last_updated = datetime.now()


@dataclass
class GeolocationResult:
    """
    Geolocation estimation result with uncertainty quantification
    """
    estimated_position: GPSCoordinate
    uncertainty_ellipse: Dict[str, float]  # semi_major, semi_minor, orientation
    confidence_score: float                # 0-1 confidence level
    
    # Triangulation metadata
    gdop: float                           # Geometric Dilution of Precision
    num_observations: int                 # Number of observations used
    observation_ids: List[str]            # Source observation IDs
    
    # Processing metadata
    processing_time_ms: float
    algorithm_used: str
    timestamp: datetime = field(default_factory=datetime.now)
    
    # Quality assessment
    meets_accuracy_requirement: bool = field(init=False)  # Within 20x20 km
    
    def __post_init__(self):
        """Assess if result meets accuracy requirements"""
        # Calculate CEP (Circular Error Probable) from uncertainty ellipse
        semi_major = self.uncertainty_ellipse.get('semi_major_km', float('inf'))
        semi_minor = self.uncertainty_ellipse.get('semi_minor_km', float('inf'))
        
        # Approximate CEP as geometric mean of ellipse axes
        cep_km = np.sqrt(semi_major * semi_minor)
        
        # Check if within 20x20 km requirement (CEP ≤ 14.14 km for square)
        self.meets_accuracy_requirement = cep_km <= 14.14
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary for API responses"""
        return {
            'position': {
                'latitude': self.estimated_position.latitude,
                'longitude': self.estimated_position.longitude,
                'altitude': self.estimated_position.altitude
            },
            'uncertainty': self.uncertainty_ellipse,
            'confidence': self.confidence_score,
            'gdop': self.gdop,
            'num_observations': self.num_observations,
            'processing_time_ms': self.processing_time_ms,
            'meets_accuracy_requirement': self.meets_accuracy_requirement,
            'timestamp': self.timestamp.isoformat()
        }


@dataclass
class ProcessingBatch:
    """
    Batch of radar observations for processing
    Includes metadata for tracking and quality assessment
    """
    observations: List[RadarObservation]
    batch_id: str
    source_region: str                    # Geographic region identifier
    processing_timestamp: datetime = field(default_factory=datetime.now)
    
    # Quality metrics
    total_observations: int = field(init=False)
    quality_distribution: Dict[DataQuality, int] = field(init=False)
    average_dfq: float = field(init=False)
    
    def __post_init__(self):
        """Calculate batch statistics"""
        self.total_observations = len(self.observations)
        
        # Calculate quality distribution
        quality_counts = {}
        dfq_values = []
        
        for obs in self.observations:
            quality = obs.data_quality
            quality_counts[quality] = quality_counts.get(quality, 0) + 1
            dfq_values.append(obs.dfq_percentage)
        
        self.quality_distribution = quality_counts
        self.average_dfq = np.mean(dfq_values) if dfq_values else 0.0
    
    def filter_by_quality(self, min_quality: DataQuality) -> 'ProcessingBatch':
        """Filter observations by minimum quality threshold"""
        quality_order = [DataQuality.INVALID, DataQuality.POOR, 
                        DataQuality.FAIR, DataQuality.GOOD, DataQuality.EXCELLENT]
        min_index = quality_order.index(min_quality)
        
        filtered_obs = [
            obs for obs in self.observations 
            if quality_order.index(obs.data_quality) >= min_index
        ]
        
        return ProcessingBatch(
            observations=filtered_obs,
            batch_id=f"{self.batch_id}_filtered",
            source_region=self.source_region
        )
    
    def get_temporal_window(self, window_seconds: float) -> List['ProcessingBatch']:
        """Split batch into temporal windows for sequence processing"""
        if not self.observations:
            return []
        
        # Sort observations by timestamp
        sorted_obs = sorted(self.observations, key=lambda x: x.timestamp)
        
        windows = []
        current_window = []
        window_start = sorted_obs[0].timestamp
        
        for obs in sorted_obs:
            time_diff = (obs.timestamp - window_start).total_seconds()
            
            if time_diff <= window_seconds:
                current_window.append(obs)
            else:
                # Create new window
                if current_window:
                    windows.append(ProcessingBatch(
                        observations=current_window,
                        batch_id=f"{self.batch_id}_window_{len(windows)}",
                        source_region=self.source_region
                    ))
                
                current_window = [obs]
                window_start = obs.timestamp
        
        # Add final window
        if current_window:
            windows.append(ProcessingBatch(
                observations=current_window,
                batch_id=f"{self.batch_id}_window_{len(windows)}",
                source_region=self.source_region
            ))
        
        return windows
