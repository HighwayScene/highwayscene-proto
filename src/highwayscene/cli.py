"""Command-line inspection for HighwayScene record files."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from .io import iter_directory, iter_frames
from .pointcloud import decode_pointcloud
from .sensors import LaserName


def _sensor_name(value: int) -> str:
    """Return a stable name for known and future sensor enum values."""
    try:
        return LaserName(value).name
    except ValueError:
        return f"UNKNOWN_{value}"


def _frame_summary(frame: Any) -> dict[str, Any]:
    """Build a JSON-serializable summary of one generated frame."""
    scans = []
    for scan in frame.lidars:
        points = decode_pointcloud(scan.pointcloud)
        scans.append(
            {
                "sensor": _sensor_name(scan.laser_name),
                "scan_timestamp_ns": scan.scan_timestamp_ns,
                "points": len(points),
                "channels": [
                    name
                    for name in (
                        "intensity",
                        "ambient",
                        "velocity",
                        "reflectivity",
                        "timestamp_offset",
                        "channel_id",
                        "horizontal_id",
                    )
                    if getattr(points, name) is not None
                ],
                "objects": len(scan.object_list),
            }
        )
    return {
        "frame_id": frame.frame_id,
        "frame_timestamp_ns": frame.frame_timestamp_ns,
        "lidars": scans,
    }


def _build_parser() -> argparse.ArgumentParser:
    """Create the argument parser."""
    parser = argparse.ArgumentParser(description="Inspect HighwayScene record files.")
    parser.add_argument("path", type=Path, help="A .pb record file or a directory of records.")
    parser.add_argument(
        "--limit",
        type=int,
        default=1,
        help="Maximum number of frames to inspect (default: 1).",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the HighwayScene record inspector.

    Args:
        argv: Optional argument sequence. Defaults to process arguments.

    Returns:
        Process exit status.
    """
    args = _build_parser().parse_args(argv)
    if args.limit <= 0:
        raise SystemExit("--limit must be positive")

    if args.path.is_dir():
        frames = iter_directory(args.path)
    elif args.path.is_file():
        frames = iter_frames(args.path)
    else:
        raise SystemExit(f"Path does not exist: {args.path}")

    summaries = []
    for frame in frames:
        summaries.append(_frame_summary(frame))
        if len(summaries) >= args.limit:
            break

    result = {"path": str(args.path), "frames": summaries}
    if args.json:
        print(json.dumps(result, indent=2))
        return 0

    print(args.path)
    for frame in summaries:
        print(
            f"Frame {frame['frame_id']} | timestamp {frame['frame_timestamp_ns']} | "
            f"{len(frame['lidars'])} LiDAR scan(s)"
        )
        for scan in frame["lidars"]:
            channels = ", ".join(scan["channels"]) or "xyz only"
            print(
                f"  {scan['sensor']}: {scan['points']} points; "
                f"channels: {channels}; objects: {scan['objects']}"
            )
    return 0


def entrypoint() -> None:
    """Run the console script and exit with its status."""
    raise SystemExit(main())
