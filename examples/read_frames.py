#!/usr/bin/env python3
"""Print frame and scan sizes from an HighwayScene record."""

from __future__ import annotations

import argparse

from highwayscene import LaserName, decode_pointcloud, iter_frames


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("record")
    args = parser.parse_args()

    for frame in iter_frames(args.record):
        print(f"frame={frame.frame_id} timestamp_ns={frame.frame_timestamp_ns}")
        for scan in frame.lidars:
            points = decode_pointcloud(scan.pointcloud)
            print(f"  sensor={LaserName(scan.laser_name).name} points={len(points)}")


if __name__ == "__main__":
    main()
