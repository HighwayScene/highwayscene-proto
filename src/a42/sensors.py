"""Compatibility exports for sensor messages."""

from highwayscene.sensors import CameraCalibration as CameraCalibration
from highwayscene.sensors import CameraFrame as CameraFrame
from highwayscene.sensors import LaserName as LaserName
from highwayscene.sensors import LidarScan as LidarScan

__all__ = ["CameraCalibration", "CameraFrame", "LaserName", "LidarScan"]
