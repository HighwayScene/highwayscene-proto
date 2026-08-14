from __future__ import annotations

import numpy as np

from a42 import Frame as LegacyTopLevelFrame
from a42.frame import Frame as LegacyFrame
from a42.io import RecordFile as LegacyRecordFile
from a42.sensors import LaserName as LegacyLaserName
from highwayscene import Frame, LaserName, LidarScan, PointCloud, RecordFile, SensorCalibration


def test_generated_messages_round_trip() -> None:
    frame = Frame(
        frame_id=42,
        frame_timestamp_ns=123456,
        lidars=[
            LidarScan(
                laser_name=LaserName.CLASS_OS0,
                scan_timestamp_ns=123450,
                pointcloud=PointCloud(cartesian=np.zeros((2, 3), dtype="<f4").tobytes()),
                calibration=SensorCalibration(
                    sensor_name="Ouster OS0",
                    vertical_scanlines=128,
                ),
            )
        ],
    )

    parsed = Frame().parse(bytes(frame))

    assert parsed.frame_id == 42
    assert parsed.lidars[0].laser_name == LaserName.CLASS_OS0
    assert parsed.lidars[0].calibration.vertical_scanlines == 128
    assert len(parsed.lidars[0].pointcloud.cartesian) == 24


def test_legacy_generated_module_imports_remain_available() -> None:
    assert LegacyTopLevelFrame is Frame
    assert LegacyFrame is Frame
    assert LegacyLaserName is LaserName
    assert LegacyRecordFile is RecordFile
