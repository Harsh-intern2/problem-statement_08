# Project File Structure for Emitter Location Enhancement System

## src/
- data_processing/
  - __init__.py
  - data_models.py
  - preprocessing.py
  - validation.py
- clustering/
  - __init__.py
  - clustering_algorithms.py  # DBSCAN, GMM, Spectral, auto-k selection
  - feature_similarity.py     # Mahalanobis, DTW, etc.
- geolocation/
  - __init__.py
  - triangulation.py         # Weighted least squares, GDOP
  - error_metrics.py         # CEP, DOP, error ellipses
- domain_adaptation/
  - __init__.py
  - feature_alignment.py     # DANN, MMD, normalization
  - pseudo_labeling.py       # Self-training, instance weighting
- uncertainty/
  - __init__.py
  - bayesian_nn.py           # Variational inference, MC dropout
  - ensemble_methods.py      # Deep/snapshot ensembles
  - calibration.py           # ECE, reliability diagrams
- deployment/
  - __init__.py
  - edge_optimization.py     # ONNX/TensorRT, Docker
  - monitoring.py            # Prometheus, logging
- api/
  - __init__.py
  - inference_api.py         # FastAPI/gRPC endpoints
- utils/
  - __init__.py
  - geo_utils.py             # Coordinate transforms, H3
  - data_io.py               # CSV/JSON I/O, schema validation
- tests/
  - __init__.py
  - test_clustering.py
  - test_geolocation.py
  - test_domain_adaptation.py
  - test_uncertainty.py
  - test_api.py

# Root-level files
- requirements.txt
- README.md
- .env.example
- Dockerfile
- setup.py
