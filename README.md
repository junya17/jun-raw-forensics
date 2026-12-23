# JUN RAW FORENSICS

A command-line tool for inspecting the sensor data inside a camera RAW file. It reports what it measures and checks whether the source file changed during analysis. It does **not** determine whether an image is authentic, edited, or AI-generated.

![Version](https://img.shields.io/badge/version-0.1.0-blue)
![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![Tests](https://img.shields.io/badge/tests-71%20passed-brightgreen)
![Status](https://img.shields.io/badge/status-research-orange)

## What you can investigate

- Compare sensor-level distributions, quantization patterns, spatial correlations and frequency content across RAW images.
- Export a machine-readable JSON report for reproducible experiments.
- Explore statistical indicators of unusual sensor data rather than rely only on EXIF metadata.

**Research prototype:** the tool does not classify an image as authentic, manipulated or AI-generated. Interpretation requires suitable reference samples and independent validation. Use a trusted sample or an isolated environment when decoding untrusted RAW files.

[Installation](#installation) · [CLI examples](#usage) · [Analysis modules](#analysis-modules) · [Limitations](#limitations)

## Overview

JUN RAW FORENSICS investigates the statistical and physical
characteristics of RAW image sensor data.

Unlike conventional metadata inspection tools, this project
analyzes the underlying sensor measurements to explore
potential indicators of image manipulation and synthetic data.

## Try it with one RAW file

Requires Python 3.11 or later. Start with a RAW file you shot yourself, such as a Sony `.ARW`. The commands below use macOS or Linux.

```bash
git clone https://github.com/junya17/jun-raw-forensics.git
cd jun-raw-forensics
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jun_raw_forensics analyze "/path/to/your-photo.ARW" --output report.json
```

Replace the input path with your own file. Choose a new output name if `report.json` already exists. Use `--json` instead of `--output report.json` to print the report to the terminal.

### How to read the result

This is an illustrative excerpt of the terminal summary, not a measurement from a real photograph:

```text
Source unchanged: True
Authenticity: NOT_EVALUATED
Status: PASS
```

- **Source unchanged:** The SHA-256 checksums taken before and after analysis match. This does not tell you what happened to the file before analysis.
- **Authenticity:** No verdict was made. Unusual statistics alone do not prove manipulation.
- **Status:** `PASS` describes the analysis run, not the authenticity of the photo. See `analyses` in the JSON for the individual results.

## Analysis Modules

| Module | Description |
|---|---|
| Sensor | Sensor statistics, histogram, and entropy |
| Bayer | Color filter array analysis |
| Quantization | Digital quantization and bit distribution |
| Noise | Signal-dependent noise characteristics |
| Spatial | Spatial correlation analysis |
| Frequency | FFT-based spectral analysis |
| Residual | Residual signal statistics |

## Architecture

```mermaid
flowchart TD
    A[RAW Image] --> B[RAW Loader]
    B --> C[Sensor Data]
    C --> D[Sensor and Bayer Analysis]
    C --> E[Quantization and Noise Analysis]
    C --> F[Spatial and Frequency Analysis]
    C --> G[Residual Analysis]
    D --> H[Integrated Analysis Engine]
    E --> H
    F --> H
    G --> H
    H --> I[JSON Forensic Report]
    B --> J[SHA-256 Integrity Verification]
    J --> I
```

## Integrity and Safety

- SHA-256 source integrity verification
- Read-only sensor arrays
- Source overwrite protection
- Existing report overwrite protection
- Analysis module fault isolation
- Strict JSON serialization

## Testing

```bash
python -m pip install -r requirements-dev.txt
python -m pytest tests/ -q
```

The current test suite contains 71 automated tests.

## Limitations

This project is an experimental research tool.

- Automated authenticity classification is not implemented.
- Statistical anomalies alone do not prove image manipulation.
- Scientific validation requires larger RAW image datasets.
- RAW decoder sandboxing is not implemented.
- Untrusted RAW files should be analyzed in an isolated environment.

## Roadmap

- Expanded camera sensor datasets
- Statistical reference profiles
- Synthetic RAW detection research
- Spatial anomaly localization
- RAW decoder isolation
- Scientific benchmarking

## Author

Junya Taniguchi

Independent developer exploring digital forensics,
sensor physics, and computational imaging.


## License

This project is licensed under the MIT License.
See [LICENSE](LICENSE) for details.

## Feedback and related projects

Bug reports, reproducible experiments and technical feedback are welcome via [GitHub Issues](https://github.com/junya17/jun-raw-forensics/issues). Please avoid including private images, credentials, network identifiers or other sensitive data in public reports.

Explore more technical projects on [Junya Taniguchi's GitHub profile](https://github.com/junya17).
