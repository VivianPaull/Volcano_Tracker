# Volcano Tracker

A Python-based scientific data processing pipeline for investigating the spatial relationship between Japanese volcanoes and regional seismic activity using publicly available geophysical datasets and geographical APIs.

**Project Status:** Functional proof of concept under active development.

## Features

- Parsing and normalization of 111 volcano records from the Japan Meteorological Agency (JMA) catalog
- Integration of recorded JMA volcanic alert levels
- Automated geocoding using alternative names, candidate matching, and fallback queries
- Retrieval of regional earthquake data through the USGS Earthquake Catalog API
- Geospatial distance calculations using the Haversine formula
- Calculation of earthquake statistics and an experimental distance-weighted seismic activity metric
- CSV and JSON exports for subsequent statistical analysis and visualization
- Modular architecture separating data processing, geocoding, and seismic analysis

## Methodology

The pipeline consists of four primary stages:

1. Parse and normalize the bilingual JMA volcano catalog.
2. Associate volcanoes with available volcanic alert records.
3. Resolve geographical coordinates through automated geocoding.
4. Retrieve and analyze earthquake activity surrounding each resolved volcano.

The default seismic analysis parameters are:

| Parameter | Default |
|---|---:|
| Search radius | 300 km |
| Historical time window | 1,200 days |
| Minimum earthquake magnitude | 5.5 |

### Seismic Activity Metric

Regional seismic activity is summarized using an experimental magnitude- and distance-weighted metric:

$$
S = \sum_{i=1}^{N} \frac{M_i}{d_i^2 + \epsilon^2}
$$

Where:

- $M_i$ is the magnitude of earthquake $i$.
- $d_i$ is the great-circle distance between the earthquake epicenter and volcano, in kilometers.
- $\epsilon$ is a numerical softening parameter of 1 km, preventing division by zero.
- $N$ is the number of earthquakes satisfying the query parameters.

This metric is intended for exploratory analysis and has not been validated as a physical model of volcanic activity or eruption probability. This is conceptually derived from the inverse-square law.

## Project Structure

```text
Volcano_Tracker/
├── main.py
├── data_processing.py
├── geocoding.py
├── seismic.py
├── data/
│   ├── jma_volcanoes.txt
│   ├── jma_status_snapshot.json
│   └── geocoding_aliases.json
└── output/
```

- `main.py` — Pipeline orchestration and configuration.
- `data_processing.py` — Catalog parsing, normalization, and status matching.
- `geocoding.py` — Geographical query generation and coordinate resolution.
- `seismic.py` — Earthquake retrieval, distance calculations, and statistical analysis.
- `data/` — Source datasets and supplementary query mappings.
- `output/` — Generated datasets.

## Technologies

- Python
- pandas — Data processing and manipulation
- NumPy — Numerical analysis
- Requests — REST API integration
- Regular expressions — Text parsing and normalization
- JSON and CSV — Data storage and serialization

## Installation

Clone the repository:

```bash
git clone https://github.com/VivianPaull/Volcano_Tracker.git
cd Volcano_Tracker
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Run the pipeline:

```bash
python main.py
```

An internet connection is required for geocoding and earthquake data retrieval.

## Data Sources

- [Japan Meteorological Agency (JMA)](https://www.jma.go.jp/) — Volcano catalog and volcanic alert information.
- [Open-Meteo Geocoding API](https://open-meteo.com/) — Geographical coordinate resolution.
- [USGS Earthquake Catalog](https://earthquake.usgs.gov/) — Historical earthquake data.

## Current Limitations

### Geocoding Accuracy

The general-purpose geocoding service does not consistently identify volcanic features. Ambiguous names, alternative romanizations, submarine volcanoes, and similarly named geographical features can produce incorrect or unresolved coordinates.

Coordinates must be independently validated before drawing scientific conclusions from the resulting datasets.

### Volcanic Alert Data

JMA alert information is currently maintained as a manually collected, incomplete snapshot rather than retrieved dynamically. Missing records do not necessarily indicate an absence of volcanic activity.

### Scientific Validity

The current seismic activity metric is heuristic and has not been calibrated against observed volcanic unrest or eruption events.

Earthquake magnitude is logarithmic, and the current weighting does not represent released seismic energy or physical stress transfer. Earthquake depth, tectonic setting, temporal clustering, and background seismic activity are not explicitly incorporated.

Spatial proximity alone does not establish a causal relationship between earthquakes and volcanic activity.

### Data Resolution

The minimum magnitude threshold excludes smaller earthquakes that may be relevant to local volcanic processes. The relatively large search radius may also include unrelated regional tectonic activity.

### Performance and Reliability

Repeated external API requests increase execution time. API caching, more robust failure recovery, systematic data validation, and automated testing are areas of ongoing development.

## Future Development

- Integration of authoritative volcano coordinate datasets
- Automated retrieval of updated JMA volcanic alert records
- Improved geographical entity matching and confidence scoring
- API response caching and request optimization
- Automated unit and integration testing
- Reproducible, timestamped data pipelines
- Incorporation of earthquake depth, temporal weighting, and tectonic context
- Statistical comparison against historical volcanic activity
- Sensitivity analysis of seismic activity metrics and model parameters
- Interactive geographical visualization and time-series analysis
- Exploration of statistically validated predictive models

## Disclaimer

This project is intended for educational and exploratory scientific purposes. It is not an operational volcanic monitoring system or validated eruption forecasting model.
