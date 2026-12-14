import json
import time

from pathlib import Path
from datetime import datetime, timezone

from engine.raw_loader import load_raw, sha256_file
from engine.sensor import analyze_sensor
from engine.bayer import analyze_bayer
from engine.quantization import analyze_quantization
from engine.noise import analyze_noise
from engine.spatial import analyze_spatial
from engine.frequency import analyze_frequency
from engine.residual import analyze_residual


ENGINE_VERSION = "0.1.0"
SCHEMA_VERSION = "1.0"


ANALYZERS = {
    "sensor": analyze_sensor,
    "bayer": analyze_bayer,
    "quantization": analyze_quantization,
    "noise": analyze_noise,
    "spatial": analyze_spatial,
    "frequency": analyze_frequency,
    "residual": analyze_residual
}


def analyze_raw(file_path):

    started = time.perf_counter()

    path = Path(file_path).expanduser().resolve()

    # Load RAW only once
    load_started = time.perf_counter()

    raw_data = load_raw(path)

    load_elapsed = time.perf_counter() - load_started

    report = {
        "engine": "jun-raw-forensics",
        "engine_version": ENGINE_VERSION,
        "schema_version": SCHEMA_VERSION,
        "analyzed_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "source": raw_data["metadata"],
        "loading_time_seconds": round(
            load_elapsed, 6
        ),
        "analyses": {},
        "summary": {},
        "integrity": {}
    }

    passed = 0
    failed = 0

    for name, analyzer in ANALYZERS.items():

        start = time.perf_counter()

        try:
            result = analyzer(raw_data)

            # Validate strict JSON compatibility
            json.dumps(
                result,
                allow_nan=False
            )

            report["analyses"][name] = {
                "status": "PASS",
                "processing_time_seconds": round(
                    time.perf_counter() - start, 6
                ),
                "result": result
            }

            passed += 1

        except Exception as exc:

            report["analyses"][name] = {
                "status": "ERROR",
                "processing_time_seconds": round(
                    time.perf_counter() - start, 6
                ),
                "error_type": type(exc).__name__,
                "error": str(exc)
            }

            failed += 1

    # Verify source integrity after analysis
    original_hash = raw_data["metadata"]["sha256"]

    final_hash = None
    integrity_error = None

    try:
        final_hash = sha256_file(path)

    except OSError as exc:
        integrity_error = str(exc)

    unchanged = original_hash == final_hash

    report["integrity"] = {
        "algorithm": "SHA-256",
        "original_sha256": original_hash,
        "final_sha256": final_hash,
        "source_unchanged": unchanged,
        "sensor_read_only": not bool(
            raw_data["sensor"].flags.writeable
        ),
        "error": integrity_error
    }

    if not unchanged:
        status = "INTEGRITY_ERROR"

    elif failed == 0:
        status = "PASS"

    elif passed == 0:
        status = "ERROR"

    else:
        status = "PARTIAL"

    report["summary"] = {
        "status": status,
        "total_modules": len(ANALYZERS),
        "passed_modules": passed,
        "failed_modules": failed,
        "total_processing_time_seconds": round(
            time.perf_counter() - started, 6
        ),
        "authenticity_verdict": "NOT_EVALUATED"
    }

    return report
