#!/usr/bin/env python3
"""Visualize one LiDAR scan without loading a complete record into memory."""

from __future__ import annotations

import argparse

import open3d as o3d

from highwayscene import LaserName, RecordFile, decode_pointcloud


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("record")
    parser.add_argument("--frame-index", type=int, default=0)
    parser.add_argument("--sensor", help="LaserName such as CLASS_OS0; defaults to first scan")
    args = parser.parse_args()

    frame = RecordFile(args.record)[args.frame_index]
    scans = frame.lidars
    if args.sensor:
        scans = [scan for scan in scans if LaserName(scan.laser_name).name == args.sensor]
    if not scans:
        raise SystemExit("Requested sensor is not present in the selected frame")

    scan = scans[0]
    points = decode_pointcloud(scan.pointcloud)
    cloud = o3d.geometry.PointCloud()
    cloud.points = o3d.utility.Vector3dVector(points.xyz)
    o3d.visualization.draw_geometries([cloud])


if __name__ == "__main__":
    main()
