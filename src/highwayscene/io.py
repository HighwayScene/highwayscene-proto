"""Read length-delimited HighwayScene Protobuf record files."""

from __future__ import annotations

import os
import struct
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import BinaryIO

from .frame import Frame

_LENGTH_HEADER = struct.Struct("<I")
DEFAULT_MAX_MESSAGE_BYTES = 256 * 1024 * 1024


class RecordFormatError(ValueError):
    """Raised when a HighwayScene record is truncated or structurally invalid."""


def _parse_frame(payload: bytes, *, record_index: int, source: str) -> Frame:
    """Parse one serialized frame and add record context to parse errors."""
    try:
        return Frame().parse(payload)
    except Exception as exc:  # betterproto exposes multiple parser exception types
        raise RecordFormatError(
            f"Cannot parse frame record {record_index} from {source}: {exc}"
        ) from exc


def _read_exact(stream: BinaryIO, size: int) -> bytes:
    """Read exactly ``size`` bytes unless the stream reaches EOF."""
    chunks: list[bytes] = []
    remaining = size
    while remaining:
        chunk = stream.read(remaining)
        if not chunk:
            break
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def iter_frame_stream(
    stream: BinaryIO,
    *,
    source: str = "<stream>",
    max_message_bytes: int = DEFAULT_MAX_MESSAGE_BYTES,
) -> Iterator[Frame]:
    """Yield frames from an open binary HighwayScene record stream.

    Args:
        stream: Binary stream positioned at the start of a length header.
        source: Human-readable source name used in error messages.
        max_message_bytes: Safety limit for a single serialized frame.

    Yields:
        Parsed frames in file order.

    Raises:
        RecordFormatError: If a header or payload is truncated, a message exceeds
            the safety limit, or a payload cannot be parsed.
        ValueError: If ``max_message_bytes`` is not positive.
    """
    if max_message_bytes <= 0:
        raise ValueError("max_message_bytes must be positive")

    record_index = 0
    byte_offset = 0
    while True:
        header = _read_exact(stream, _LENGTH_HEADER.size)
        if not header:
            return
        if len(header) != _LENGTH_HEADER.size:
            raise RecordFormatError(
                f"Truncated length header at byte {byte_offset} in {source}: "
                f"expected 4 bytes, got {len(header)}"
            )

        message_size = _LENGTH_HEADER.unpack(header)[0]
        if message_size > max_message_bytes:
            raise RecordFormatError(
                f"Frame record {record_index} in {source} declares {message_size} bytes, "
                f"exceeding the {max_message_bytes}-byte safety limit"
            )

        payload = _read_exact(stream, message_size)
        if len(payload) != message_size:
            raise RecordFormatError(
                f"Truncated frame record {record_index} at byte {byte_offset + 4} in "
                f"{source}: expected {message_size} bytes, got {len(payload)}"
            )

        yield _parse_frame(payload, record_index=record_index, source=source)
        byte_offset += _LENGTH_HEADER.size + message_size
        record_index += 1


def iter_frames(
    path: str | os.PathLike[str],
    *,
    max_message_bytes: int = DEFAULT_MAX_MESSAGE_BYTES,
) -> Iterator[Frame]:
    """Yield frames from one HighwayScene ``.pb`` record without loading it into memory.

    Args:
        path: Path to a length-delimited HighwayScene record file.
        max_message_bytes: Safety limit for a single serialized frame.

    Yields:
        Parsed frames in file order.
    """
    record_path = Path(path)
    with record_path.open("rb") as stream:
        yield from iter_frame_stream(
            stream,
            source=str(record_path),
            max_message_bytes=max_message_bytes,
        )


def iter_record_paths(directory: str | os.PathLike[str]) -> Iterator[Path]:
    """Yield ``.pb`` files from a directory in lexical order.

    Args:
        directory: Directory containing HighwayScene record files.

    Yields:
        Paths to direct child files with the ``.pb`` suffix.
    """
    root = Path(directory)
    if not root.is_dir():
        raise NotADirectoryError(root)
    yield from sorted(path for path in root.iterdir() if path.is_file() and path.suffix == ".pb")


def iter_directory(
    directory: str | os.PathLike[str],
    *,
    max_message_bytes: int = DEFAULT_MAX_MESSAGE_BYTES,
) -> Iterator[Frame]:
    """Yield frames from all HighwayScene records in a directory.

    Args:
        directory: Directory containing HighwayScene ``.pb`` files.
        max_message_bytes: Safety limit for a single serialized frame.

    Yields:
        Parsed frames, ordered first by filename and then by file position.
    """
    for path in iter_record_paths(directory):
        yield from iter_frames(path, max_message_bytes=max_message_bytes)


class RecordFile(Sequence[Frame]):
    """Indexed, random-access view of one HighwayScene record file.

    Construction reads only the four-byte length headers and seeks over payloads.
    Individual messages are parsed on access, so even large record files remain
    inexpensive to inspect.
    """

    def __init__(
        self,
        path: str | os.PathLike[str],
        *,
        max_message_bytes: int = DEFAULT_MAX_MESSAGE_BYTES,
    ) -> None:
        """Index a HighwayScene record file.

        Args:
            path: Path to the record file.
            max_message_bytes: Safety limit for a single serialized frame.

        Raises:
            FileNotFoundError: If the record does not exist.
            RecordFormatError: If a header, size, or payload boundary is invalid.
            ValueError: If ``max_message_bytes`` is not positive.
        """
        if max_message_bytes <= 0:
            raise ValueError("max_message_bytes must be positive")
        self.path = Path(path)
        self.max_message_bytes = max_message_bytes
        self._entries = self._build_index()

    def _build_index(self) -> tuple[tuple[int, int], ...]:
        """Return ``(payload_offset, payload_size)`` entries for the record."""
        file_size = self.path.stat().st_size
        entries: list[tuple[int, int]] = []
        with self.path.open("rb") as stream:
            while stream.tell() < file_size:
                header_offset = stream.tell()
                header = stream.read(_LENGTH_HEADER.size)
                if len(header) != _LENGTH_HEADER.size:
                    raise RecordFormatError(
                        f"Truncated length header at byte {header_offset} in {self.path}"
                    )
                message_size = _LENGTH_HEADER.unpack(header)[0]
                if message_size > self.max_message_bytes:
                    raise RecordFormatError(
                        f"Frame record {len(entries)} in {self.path} declares "
                        f"{message_size} bytes, exceeding the {self.max_message_bytes}-byte "
                        "safety limit"
                    )
                payload_offset = stream.tell()
                payload_end = payload_offset + message_size
                if payload_end > file_size:
                    raise RecordFormatError(
                        f"Truncated frame record {len(entries)} at byte {payload_offset} in "
                        f"{self.path}: expected {message_size} bytes, only "
                        f"{file_size - payload_offset} remain"
                    )
                entries.append((payload_offset, message_size))
                stream.seek(message_size, os.SEEK_CUR)
        return tuple(entries)

    def __len__(self) -> int:
        """Return the number of frames in the record."""
        return len(self._entries)

    def __getitem__(self, index: int | slice) -> Frame | list[Frame]:
        """Parse one frame by index or a list of frames for a slice."""
        if isinstance(index, slice):
            return [self[position] for position in range(*index.indices(len(self)))]

        normalized_index = index
        if normalized_index < 0:
            normalized_index += len(self)
        if normalized_index < 0 or normalized_index >= len(self):
            raise IndexError("record frame index out of range")

        offset, size = self._entries[normalized_index]
        with self.path.open("rb") as stream:
            stream.seek(offset)
            payload = _read_exact(stream, size)
        if len(payload) != size:
            raise RecordFormatError(
                f"Frame record {normalized_index} in {self.path} changed after indexing"
            )
        return _parse_frame(payload, record_index=normalized_index, source=str(self.path))

    def __iter__(self) -> Iterator[Frame]:
        """Yield frames in file order."""
        return iter_frames(self.path, max_message_bytes=self.max_message_bytes)
