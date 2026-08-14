"""Public API for the HighwayScene Protobuf schema and HighwayScene reader."""

from .common import SensorCalibration
from .data import PointCloud
from .frame import Frame
from .io import (
    DEFAULT_MAX_MESSAGE_BYTES,
    RecordFile,
    RecordFormatError,
    iter_directory,
    iter_frame_stream,
    iter_frames,
    iter_record_paths,
)
from .label import Dimensions, ObjectBBox, Orientation, Position, Velocity
from .pointcloud import PointCloudArrays, PointCloudFormatError, decode_pointcloud
from .sensors import CameraCalibration, CameraFrame, LaserName, LidarScan

__version__ = "1.0.0"

__all__ = [
    "DEFAULT_MAX_MESSAGE_BYTES",
    "CameraCalibration",
    "CameraFrame",
    "Dimensions",
    "Frame",
    "LaserName",
    "LidarScan",
    "ObjectBBox",
    "Orientation",
    "PointCloud",
    "PointCloudArrays",
    "PointCloudFormatError",
    "Position",
    "RecordFile",
    "RecordFormatError",
    "SensorCalibration",
    "Velocity",
    "decode_pointcloud",
    "iter_directory",
    "iter_frame_stream",
    "iter_frames",
    "iter_record_paths",
]
