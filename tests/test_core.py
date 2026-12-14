import numpy as np

from engine.sensor import analyze_sensor
from engine.bayer import (
    split_channels,
    analyze_bayer
)


def test_sensor_pixel_count(raw_data):

    result = analyze_sensor(raw_data)

    assert result["pixel_count"] == 16384


def test_sensor_value_range(raw_data):

    result = analyze_sensor(raw_data)

    assert result["minimum"] >= 512
    assert result["maximum"] < 4096


def test_sensor_entropy(raw_data):

    result = analyze_sensor(raw_data)

    assert 0 < result["entropy_bits"] <= 16


def test_sensor_histogram(raw_data):

    result = analyze_sensor(raw_data)

    assert sum(
        result["histogram"]["counts"]
    ) == 16384


def test_bayer_channels(raw_data):

    channels = split_channels(raw_data)

    assert set(channels) == {
        "R", "G1", "G2", "B"
    }


def test_bayer_channel_shape(raw_data):

    channels = split_channels(raw_data)

    for channel in channels.values():

        assert channel["data"].shape == (
            64, 64
        )


def test_bayer_pixel_count(raw_data):

    result = analyze_bayer(raw_data)

    total = sum(
        channel["pixel_count"]
        for channel in result["channels"].values()
    )

    assert total == 16384


def test_bayer_channel_alignment(raw_data):

    channels = split_channels(raw_data)

    sensor = raw_data["sensor"]

    np.testing.assert_array_equal(
        channels["R"]["data"],
        sensor[0::2, 0::2]
    )

    np.testing.assert_array_equal(
        channels["G1"]["data"],
        sensor[0::2, 1::2]
    )

    np.testing.assert_array_equal(
        channels["G2"]["data"],
        sensor[1::2, 0::2]
    )

    np.testing.assert_array_equal(
        channels["B"]["data"],
        sensor[1::2, 1::2]
    )


def test_source_not_modified(raw_data):

    original = raw_data["sensor"].copy()

    analyze_sensor(raw_data)
    analyze_bayer(raw_data)

    np.testing.assert_array_equal(
        raw_data["sensor"],
        original
    )

    assert not raw_data["sensor"].flags.writeable
