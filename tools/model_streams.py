"""Byte layout shared by the Android reader and the offline scene tools.

FLM3 is the unfiltered delta stream. FLM4 stores small deltas as signed
bytes. In each attribute or index block, -128 points to the next full-width
word at the end of that block. Nothing changes in the GPU buffers.
"""
import struct
import zlib

import numpy as np

HEADER = struct.Struct('<4s6I17fI')
BLOCK = 8192
EXCEPTIONS = struct.Struct('<H')


def blocks(points, total):
    """Every vertex lane and the index stream start on their own block."""
    for count, dtype in [(points, '<i2')] * 6 + [(total, '<i4')]:
        for start in range(0, count, BLOCK):
            yield min(count - start, BLOCK), np.dtype(dtype)


def narrow(raw, points, total):
    """Filter the six vertex lanes and the indices. Keep coverage unchanged."""
    result = bytearray()
    pos = 0
    for n, dtype in blocks(points, total):
        delta = np.frombuffer(raw, dtype, n, pos)
        pos += delta.nbytes
        escape = (delta < -127) | (delta > 127)
        words = delta[escape]
        result.extend(EXCEPTIONS.pack(words.size))
        result.extend(np.where(escape, -128, delta).astype('i1').tobytes())
        result.extend(words.tobytes())
    result.extend(memoryview(raw)[pos:])
    return bytes(result)


def decoded(data):
    """Return FLM3 delta bytes for either storage layout, before prefix sums."""
    magic, _, total, points, width, height, top, *_ = HEADER.unpack_from(data)
    if magic not in (b'FLM3', b'FLM4') or top > height:
        raise ValueError('Unsupported Flux model')
    raw = zlib.decompress(data[HEADER.size:])
    if magic == b'FLM4':
        result = bytearray()
        pos = 0
        for n, dtype in blocks(points, total):
            if pos + EXCEPTIONS.size + n > len(raw):
                raise ValueError('Truncated model block')
            count, = EXCEPTIONS.unpack_from(raw, pos)
            pos += EXCEPTIONS.size
            delta = np.frombuffer(raw, 'i1', n, pos).astype(dtype)
            pos += n
            escape = delta == -128
            if np.count_nonzero(escape) != count:
                raise ValueError('Invalid wide delta count')
            delta[escape] = np.frombuffer(raw, dtype, count, pos)
            pos += count * dtype.itemsize
            result.extend(delta.tobytes())
        result.extend(memoryview(raw)[pos:])
        raw = bytes(result)
    if len(raw) != 12*points + 4*total + width*(height-top):
        raise ValueError('Model geometry and coverage do not match the header')
    return raw


def encode(header, raw, compress, *, compact=False):
    """Keep the camera and layout header, updating only the format identifier."""
    if compact:
        _, _, total, points, *_ = HEADER.unpack(header)
        raw = narrow(raw, points, total)
    return (b'FLM4' if compact else b'FLM3') + header[4:] + compress(raw)
