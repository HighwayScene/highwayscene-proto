from __future__ import annotations

import numpy as np
import pytest

from highwayscene import PointCloud, PointCloudFormatError, decode_pointcloud


def _pointcloud() -> PointCloud:
    point_count = 3
    return PointCloud(
        cartesian=np.arange(point_count * 3, dtype="<f4").tobytes(),
        intensity=np.arange(point_count, dtype="<u2").tobytes(),
        ambient=(np.arange(point_count, dtype="<u2") + 10).tobytes(),
        velocity=np.linspace(0.0, 1.0, point_count, dtype="<f4").tobytes(),
        reflectivity=(np.arange(point_count, dtype="<u2") + 20).tobytes(),
        timestamp_offset=np.arange(point_count, dtype="<u8").tobytes(),
        channel_id=np.arange(point_count, dtype="<u2").tobytes(),
        horizontal_id=(np.arange(point_count, dtype="<u2") + 30).tobytes(),
    )


def test_decode_all_channels() -> None:
    arrays = decode_pointcloud(_pointcloud())

    assert arrays.xyz.shape == (3, 3)
    assert arrays.xyz.dtype == np.dtype("<f4")
    assert arrays.intensity is not None and arrays.intensity.dtype == np.dtype("<u2")
    assert arrays.ambient is not None and arrays.ambient.tolist() == [10, 11, 12]
    assert arrays.velocity is not None and arrays.velocity.dtype == np.dtype("<f4")
    assert arrays.reflectivity is not None and arrays.reflectivity.tolist() == [20, 21, 22]
    assert arrays.timestamp_offset is not None
    assert arrays.channel_id is not None and arrays.channel_id.tolist() == [0, 1, 2]
    assert arrays.horizontal_id is not None and arrays.horizontal_id.tolist() == [30, 31, 32]
    assert len(arrays) == 3
    assert not arrays.xyz.flags.writeable


def test_empty_optional_channels_are_none() -> None:
    pointcloud = PointCloud(cartesian=np.zeros((2, 3), dtype="<f4").tobytes())
    arrays = decode_pointcloud(pointcloud)

    assert len(arrays) == 2
    assert arrays.intensity is None
    assert arrays.velocity is None
    assert arrays.horizontal_id is None


def test_copy_returns_writable_arrays() -> None:
    arrays = decode_pointcloud(_pointcloud(), copy=True)

    assert arrays.xyz.flags.writeable
    assert arrays.channel_id is not None and arrays.channel_id.flags.writeable


def test_invalid_cartesian_length_is_rejected() -> None:
    with pytest.raises(PointCloudFormatError, match="cartesian"):
        decode_pointcloud(PointCloud(cartesian=b"invalid"))


def test_misaligned_optional_channel_is_rejected() -> None:
    pointcloud = PointCloud(
        cartesian=np.zeros((1, 3), dtype="<f4").tobytes(),
        channel_id=b"x",
    )
    with pytest.raises(PointCloudFormatError, match="aligned"):
        decode_pointcloud(pointcloud)


def test_mismatched_channel_length_is_rejected() -> None:
    pointcloud = PointCloud(
        cartesian=np.zeros((2, 3), dtype="<f4").tobytes(),
        velocity=np.zeros(1, dtype="<f4").tobytes(),
    )
    with pytest.raises(PointCloudFormatError, match="1 values for 2"):
        decode_pointcloud(pointcloud)
