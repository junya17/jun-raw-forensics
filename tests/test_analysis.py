import json

import numpy as np
import pytest

from engine.quantization import analyze_quantization
from engine.noise import analyze_noise
from engine.spatial import analyze_spatial
from engine.frequency import analyze_frequency
from engine.residual import analyze_residual


def constant_raw(raw_data, value=1024):

    sensor = np.full_like(
        raw_data["sensor"],
        value
    )

    sensor.setflags(write=False)

    return {
        **raw_data,
        "sensor": sensor
    }


# QUANTIZATION


def test_quantization_unique_values(raw_data):

    result = analyze_quantization(raw_data)

    expected = np.unique(
        raw_data["sensor"]
    ).size

    assert result["unique_values"] == expected


def test_quantization_modulo(raw_data):

    result = analyze_quantization(raw_data)

    for entry in result["modulo"].values():

        assert sum(entry["counts"]) == 16384

        assert sum(
            entry["percentages"]
        ) == pytest.approx(100.0)


def test_quantization_bit_counts(raw_data):

    result = analyze_quantization(raw_data)

    for entry in result["bit_distribution"].values():

        assert (
            entry["zeros"] + entry["ones"]
        ) == 16384


def test_quantization_constant(raw_data):

    result = analyze_quantization(
        constant_raw(raw_data)
    )

    assert result["unique_values"] == 1
    assert result["value_gaps"] is None


# NOISE


def test_noise_block_count(raw_data):

    result = analyze_noise(
        raw_data,
        block_size=16
    )

    assert result["total_blocks"] == 16
    assert result["valid_blocks"] == 16


def test_noise_constant(raw_data):

    result = analyze_noise(
        constant_raw(raw_data)
    )

    assert result["mean_variance"] == 0
    assert result["median_variance"] == 0
    assert result["signal_variance_correlation"] is None


def test_noise_saturated(raw_data):

    result = analyze_noise(
        constant_raw(raw_data, 16383)
    )

    assert result["valid_blocks"] == 0
    assert result["mean_variance"] is None


def test_noise_invalid_block_size(raw_data):

    with pytest.raises(ValueError):

        analyze_noise(
            raw_data,
            block_size=1
        )


# SPATIAL


def test_spatial_correlation_range(raw_data):

    result = analyze_spatial(
        raw_data,
        lags=(1, 2, 4)
    )

    for entry in result["correlations"]:

        assert -1 <= entry["horizontal"] <= 1
        assert -1 <= entry["vertical"] <= 1


def test_spatial_constant(raw_data):

    result = analyze_spatial(
        constant_raw(raw_data),
        lags=(1,)
    )

    entry = result["correlations"][0]

    assert entry["horizontal"] is None
    assert entry["vertical"] is None


def test_spatial_invalid_lag(raw_data):

    with pytest.raises(ValueError):

        analyze_spatial(
            raw_data,
            lags=(0,)
        )


def test_spatial_large_lag(raw_data):

    result = analyze_spatial(
        raw_data,
        lags=(128,)
    )

    entry = result["correlations"][0]

    assert entry["horizontal"] is None
    assert entry["vertical"] is None


# FREQUENCY


def test_frequency_ratio_sum(raw_data):

    result = analyze_frequency(raw_data)

    total = sum([
        result["low_frequency_ratio"],
        result["mid_frequency_ratio"],
        result["high_frequency_ratio"]
    ])

    assert total == pytest.approx(1.0)


def test_frequency_constant(raw_data):

    result = analyze_frequency(
        constant_raw(raw_data)
    )

    assert result["total_power"] == 0
    assert result["low_frequency_ratio"] is None
    assert result["spectral_centroid"] is None


def test_frequency_invalid_patch(raw_data):

    with pytest.raises(ValueError):

        analyze_frequency(
            raw_data,
            patch_size=0
        )


def test_frequency_periodic_signal(raw_data):

    sensor = raw_data["sensor"].copy()

    x = np.arange(64)

    wave = (
        2048 + 512 * np.cos(
            2 * np.pi * 0.375 * x
        )
    ).astype(np.uint16)

    sensor[0::2, 1::2] = wave

    result = analyze_frequency({
        **raw_data,
        "sensor": sensor
    })

    assert result["high_frequency_ratio"] > 0.95


# RESIDUAL


def test_residual_constant(raw_data):

    result = analyze_residual(
        constant_raw(raw_data)
    )

    assert result["mean"] == pytest.approx(
        0.0, abs=1e-9
    )

    assert result["std_deviation"] == pytest.approx(
        0.0, abs=1e-9
    )


def test_residual_mean(raw_data):

    result = analyze_residual(raw_data)

    assert abs(result["mean"]) < 1e-6


def test_residual_invalid_sigma(raw_data):

    with pytest.raises(ValueError):

        analyze_residual(
            raw_data,
            sigma=0
        )


def test_residual_correlation(raw_data):

    result = analyze_residual(raw_data)

    assert -1 <= result["horizontal_correlation"] <= 1
    assert -1 <= result["vertical_correlation"] <= 1


# CROSS-MODULE VALIDATION


@pytest.mark.parametrize(
    "analyzer",
    [
        analyze_quantization,
        analyze_noise,
        analyze_spatial,
        analyze_frequency,
        analyze_residual
    ]
)
def test_json_serialization(raw_data, analyzer):

    result = analyzer(raw_data)

    json.dumps(
        result,
        allow_nan=False
    )


@pytest.mark.parametrize(
    "analyzer",
    [
        analyze_quantization,
        analyze_noise,
        analyze_spatial,
        analyze_frequency,
        analyze_residual
    ]
)
def test_sensor_unchanged(raw_data, analyzer):

    original = raw_data["sensor"].copy()

    analyzer(raw_data)

    np.testing.assert_array_equal(
        raw_data["sensor"],
        original
    )

    assert not raw_data["sensor"].flags.writeable
