"""Compatibility API for the former ``a42`` package name."""

from highwayscene import DEFAULT_MAX_MESSAGE_BYTES as DEFAULT_MAX_MESSAGE_BYTES
from highwayscene import CameraCalibration as CameraCalibration
from highwayscene import CameraFrame as CameraFrame
from highwayscene import Dimensions as Dimensions
from highwayscene import Frame as Frame
from highwayscene import LaserName as LaserName
from highwayscene import LidarScan as LidarScan
from highwayscene import ObjectBBox as ObjectBBox
from highwayscene import Orientation as Orientation
from highwayscene import PointCloud as PointCloud
from highwayscene import PointCloudArrays as PointCloudArrays
from highwayscene import PointCloudFormatError as PointCloudFormatError
from highwayscene import Position as Position
from highwayscene import RecordFile as RecordFile
from highwayscene import RecordFormatError as RecordFormatError
from highwayscene import SensorCalibration as SensorCalibration
from highwayscene import Velocity as Velocity
from highwayscene import __version__ as __version__
from highwayscene import decode_pointcloud as decode_pointcloud
from highwayscene import iter_directory as iter_directory
from highwayscene import iter_frame_stream as iter_frame_stream
from highwayscene import iter_frames as iter_frames
from highwayscene import iter_record_paths as iter_record_paths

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
