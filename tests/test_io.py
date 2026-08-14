from __future__ import annotations

import io
import struct
from collections.abc import Iterable
from pathlib import Path

import pytest

from highwayscene import (
    Frame,
    RecordFile,
    RecordFormatError,
    iter_directory,
    iter_frame_stream,
    iter_frames,
)


def _record_bytes(frames: Iterable[Frame]) -> bytes:
    chunks = []
    for frame in frames:
        payload = bytes(frame)
        chunks.extend((struct.pack("<I", len(payload)), payload))
    return b"".join(chunks)


def _write_record(path: Path, frames: Iterable[Frame]) -> None:
    path.write_bytes(_record_bytes(frames))


def test_streaming_and_random_access(tmp_path: Path) -> None:
    frames = [Frame(frame_id=10 + index, frame_timestamp_ns=100 + index) for index in range(3)]
    record_path = tmp_path / "record.pb"
    _write_record(record_path, frames)

    assert [frame.frame_id for frame in iter_frames(record_path)] == [10, 11, 12]

    record = RecordFile(record_path)
    assert len(record) == 3
    assert record[0].frame_id == 10
    assert record[-1].frame_id == 12
    assert [frame.frame_id for frame in record[1:]] == [11, 12]
    assert [frame.frame_id for frame in record] == [10, 11, 12]
    with pytest.raises(IndexError):
        _ = record[3]


def test_directory_iteration_is_lexically_ordered(tmp_path: Path) -> None:
    _write_record(tmp_path / "b.pb", [Frame(frame_id=2)])
    _write_record(tmp_path / "a.pb", [Frame(frame_id=1)])
    (tmp_path / "ignore.txt").write_text("not a record", encoding="utf-8")

    assert [frame.frame_id for frame in iter_directory(tmp_path)] == [1, 2]


@pytest.mark.parametrize(
    ("payload", "message"),
    [
        (b"\x01\x00", "Truncated length header"),
        (struct.pack("<I", 8) + b"short", "Truncated frame record"),
    ],
)
def test_truncated_records_raise_contextual_errors(payload: bytes, message: str) -> None:
    with pytest.raises(RecordFormatError, match=message):
        list(iter_frame_stream(io.BytesIO(payload), source="test.pb"))


def test_message_size_limit_is_enforced() -> None:
    payload = struct.pack("<I", 11)
    with pytest.raises(RecordFormatError, match="safety limit"):
        list(iter_frame_stream(io.BytesIO(payload), max_message_bytes=10))


def test_record_file_detects_truncated_payload(tmp_path: Path) -> None:
    record_path = tmp_path / "broken.pb"
    record_path.write_bytes(struct.pack("<I", 100) + b"short")

    with pytest.raises(RecordFormatError, match="Truncated frame record"):
        RecordFile(record_path)


def test_nonpositive_size_limit_is_rejected(tmp_path: Path) -> None:
    record_path = tmp_path / "empty.pb"
    record_path.write_bytes(b"")

    with pytest.raises(ValueError, match="positive"):
        RecordFile(record_path, max_message_bytes=0)
    with pytest.raises(ValueError, match="positive"):
        list(iter_frames(record_path, max_message_bytes=0))
