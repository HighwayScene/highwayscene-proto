"""Compatibility exports for record reading."""

from highwayscene.io import DEFAULT_MAX_MESSAGE_BYTES as DEFAULT_MAX_MESSAGE_BYTES
from highwayscene.io import RecordFile as RecordFile
from highwayscene.io import RecordFormatError as RecordFormatError
from highwayscene.io import iter_directory as iter_directory
from highwayscene.io import iter_frame_stream as iter_frame_stream
from highwayscene.io import iter_frames as iter_frames
from highwayscene.io import iter_record_paths as iter_record_paths

__all__ = [
    "DEFAULT_MAX_MESSAGE_BYTES",
    "RecordFile",
    "RecordFormatError",
    "iter_directory",
    "iter_frame_stream",
    "iter_frames",
    "iter_record_paths",
]
