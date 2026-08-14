"""Convert HighwayScene point-cloud byte fields into typed NumPy arrays."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

from .data import PointCloud


class PointCloudFormatError(ValueError):
    """Raised when point-cloud byte fields have incompatible lengths."""


@dataclass(frozen=True, slots=True)
class PointCloudArrays:
    """Decoded arrays from one HighwayScene point cloud.

    Optional sensor-specific channels are ``None`` when their Protobuf byte field
    is empty. Unless ``copy=True`` is passed to :func:`decode_pointcloud`, arrays
    are zero-copy, read-only views of the message bytes.
    """

    xyz: npt.NDArray[np.float32]
    intensity: npt.NDArray[np.uint16] | None = None
    ambient: npt.NDArray[np.uint16] | None = None
    velocity: npt.NDArray[np.float32] | None = None
    reflectivity: npt.NDArray[np.uint16] | None = None
    timestamp_offset: npt.NDArray[np.uint64] | None = None
    channel_id: npt.NDArray[np.uint16] | None = None
    horizontal_id: npt.NDArray[np.uint16] | None = None

    def __len__(self) -> int:
        """Return the number of Cartesian points."""
        return self.xyz.shape[0]


def _decode_optional(
    payload: bytes,
    *,
    dtype: np.dtype,
    name: str,
    point_count: int,
    copy: bool,
) -> np.ndarray | None:
    """Decode and validate one optional per-point byte field."""
    if not payload:
        return None
    if len(payload) % dtype.itemsize:
        raise PointCloudFormatError(
            f"{name} contains {len(payload)} bytes, which is not aligned to {dtype}"
        )
    values = np.frombuffer(payload, dtype=dtype)
    if values.size != point_count:
        raise PointCloudFormatError(
            f"{name} contains {values.size} values for {point_count} Cartesian points"
        )
    return values.copy() if copy else values


def decode_pointcloud(pointcloud: PointCloud, *, copy: bool = False) -> PointCloudArrays:
    """Decode a HighwayScene point cloud into typed NumPy arrays.

    Args:
        pointcloud: Generated Protobuf point-cloud message.
        copy: Copy arrays into writable memory. The default returns zero-copy,
            read-only views backed by immutable message bytes.

    Returns:
        Cartesian coordinates and all available per-point channels.

    Raises:
        PointCloudFormatError: If any populated byte field is malformed or does
            not contain exactly one value per Cartesian point.
    """
    xyz_dtype = np.dtype("<f4")
    if len(pointcloud.cartesian) % (3 * xyz_dtype.itemsize):
        raise PointCloudFormatError(
            "cartesian must contain interleaved little-endian float32 xyz triples"
        )

    xyz = np.frombuffer(pointcloud.cartesian, dtype=xyz_dtype).reshape(-1, 3)
    if copy:
        xyz = xyz.copy()
    point_count = xyz.shape[0]

    field_specs = {
        "intensity": (pointcloud.intensity, np.dtype("<u2")),
        "ambient": (pointcloud.ambient, np.dtype("<u2")),
        "velocity": (pointcloud.velocity, np.dtype("<f4")),
        "reflectivity": (pointcloud.reflectivity, np.dtype("<u2")),
        "timestamp_offset": (pointcloud.timestamp_offset, np.dtype("<u8")),
        "channel_id": (pointcloud.channel_id, np.dtype("<u2")),
        "horizontal_id": (pointcloud.horizontal_id, np.dtype("<u2")),
    }
    decoded = {
        name: _decode_optional(
            payload,
            dtype=dtype,
            name=name,
            point_count=point_count,
            copy=copy,
        )
        for name, (payload, dtype) in field_specs.items()
    }
    return PointCloudArrays(xyz=xyz, **decoded)
