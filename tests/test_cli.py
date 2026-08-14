from __future__ import annotations

import json
import struct
from pathlib import Path

import numpy as np

from highwayscene import Frame, LaserName, LidarScan, PointCloud
from highwayscene.cli import main


def test_cli_json_summary(tmp_path: Path, capsys) -> None:
    frame = Frame(
        frame_id=7,
        frame_timestamp_ns=123,
        lidars=[
            LidarScan(
                laser_name=LaserName.CLASS_QB2,
                pointcloud=PointCloud(
                    cartesian=np.zeros((2, 3), dtype="<f4").tobytes(),
                    channel_id=np.array([1, 2], dtype="<u2").tobytes(),
                    horizontal_id=np.array([3, 4], dtype="<u2").tobytes(),
                ),
            )
        ],
    )
    payload = bytes(frame)
    record_path = tmp_path / "sample.pb"
    record_path.write_bytes(struct.pack("<I", len(payload)) + payload)

    assert main([str(record_path), "--json"]) == 0
    result = json.loads(capsys.readouterr().out)

    assert result["frames"][0]["frame_id"] == 7
    scan = result["frames"][0]["lidars"][0]
    assert scan["sensor"] == "CLASS_QB2"
    assert scan["points"] == 2
    assert scan["channels"] == ["channel_id", "horizontal_id"]
