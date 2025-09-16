# Product Requirements Document (PRD): Emitter Location Enhancement for Unlabeled, Domain-Shifted Radar Data

## 1. Problem Statement

Modern airborne radar systems must accurately estimate the geolocation of radar emitters based on aircraft-based observations. While supervised models perform well in regions with labeled data and ground-truth emitter positions, real-world deployments often require adaptation to new regions (domain shift) with unlabeled, unverified data. The challenge is to automatically identify the number and locations of emitters in such environments, achieving high accuracy (within a 20×20 km probable error area) without access to ground-truth labels.

## 2. Objectives

- Accurately estimate emitter geolocations from aircraft-based radar observations in new, unlabeled regions.
- Automatically determine the number of emitters present in the data.
- Achieve localization accuracy within a 20×20 km probable error area.
- Ensure robust performance despite domain shift (e.g., different geography, signal propagation, or emitter characteristics).
- Operate without ground-truth validation in the target region.

## 3. User Stories

- As a radar analyst, I want to process new airborne radar datasets and receive a list of estimated emitter locations and their probable error areas, even when no ground-truth is available.
- As a system integrator, I want the model to adapt to new regions without retraining on labeled data from those regions.
- As an operator, I want to know the confidence or uncertainty associated with each estimated emitter location.

## 4. Functional Requirements

- Ingest and preprocess aircraft-based radar observation data (Frequency, PRI, Pulse Width, Timestamp, DFQ, AoA, receiver coordinates).
- Cluster or group signals to infer the number of unique emitters present (unsupervised or semi-supervised learning).
- Estimate the geolocation of each inferred emitter using triangulation or advanced geospatial models.
- Quantify and report uncertainty for each estimated location (e.g., error ellipse, confidence interval).
- Support domain adaptation to handle geographic and environmental differences between training and deployment regions.
- Output results in a standardized format for downstream analysis and visualization.

## 5. Non-Functional Requirements

- Quasi real-time processing (target inference latency <100ms per pulse group).
- Scalable to large datasets (thousands of pulses per mission).
- Deployable on edge hardware (GPU-accelerated, containerized).
- Modular architecture for easy integration and updates.

## 6. Constraints & Assumptions

- No ground-truth emitter locations are available in the deployment region.
- Emitter signal characteristics may differ from those in the training region.
- Aircraft receiver positions are accurately known (GPS quality).
- Data may contain noise, outliers, and varying DFQ (Direction Finding Quality).

## 7. Evaluation Metrics

- Localization accuracy (Mean Absolute Error, CEP, DOP where possible).
- Uncertainty quantification (calibration curves, ECE, PICP).
- Clustering quality (internal metrics: silhouette score, Davies-Bouldin index).
- Real-time performance (latency, throughput).

## 8. Deployment & Operational Considerations

- Support for edge deployment (Docker, ONNX/TensorRT optimization).
- Model versioning and A/B testing for continuous improvement.
- Monitoring for performance drift and fallback mechanisms for high-uncertainty cases.

## 9. Success Criteria

- The system can process unlabeled, domain-shifted radar data and output emitter locations with uncertainty bounds, achieving accuracy within the required 20×20 km probable area in simulated or retrospective tests.
- The system is robust to domain shift and does not require ground-truth data for adaptation.
- The system meets real-time and scalability requirements for operational deployment.
