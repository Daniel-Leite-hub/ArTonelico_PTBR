"""Build and independently decode the AT1 Undub text patch (Python 3.11+, xdelta3 3.2.2)."""
import argparse
import hashlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from artonelico_tool.iso import SECTOR, find

BASE = '9445fa79b209666eb4f64dbbdc018056c29238f35e021f30757b28249bb2a43f'
TARGET = 'fe182a24afac6beabb0ecb7776ebefb45c327e4b2b48f5c8a435bcab62a88923'
HEADER = bytes.fromhex('d6 c3 c4 00 00')
WINDOW = 4 * 1024 * 1024


def number(value):
    """VCDIFF uses big-endian base-128 integers."""
    result = bytearray([value & 127])
    while value > 127:
        value >>= 7
        result.append(128 | (value & 127))
    return bytes(reversed(result))


def read_number(stream):
    value = 0
    while True:
        byte = stream.read(1)[0]
        value = (value << 7) | (byte & 127)
        if byte < 128:
            return value


def copy_window(offset, data):
    # One COPY (SELF, address zero) against the matching range of the base ISO.
    size = number(len(data))
    instruction = b'\x13' + size
    body = (size + bytes([0, 0, len(instruction), 1]) +
            zlib.adler32(data).to_bytes(4, 'big') + instruction + b'\0')
    return b'\x05' + size + number(offset) + number(len(body)) + body


def delta_window(exe, offset, source, target, work):
    # Encode against the corresponding original ISO member, even when the
    # translated member moved several GiB away. Only the source position changes.
    old, new = work / 'old.bin', work / 'new.bin'
    old.write_bytes(source)
    new.write_bytes(target)
    raw = subprocess.check_output([exe, '-e', '-9', '-a', '-A', '-D', '-S', 'none',
                                   '-W', str(WINDOW), '-c', '-s', old, new])
    stream = io.BytesIO(raw)
    if stream.read(5) != HEADER or stream.read(1) != b'\x05':
        raise ValueError('Expected standard VCD_SOURCE with Adler-32')
    length, position = read_number(stream), read_number(stream)
    size = read_number(stream)
    body = stream.read()
    if len(body) != size or read_number(io.BytesIO(body)) != len(target):
        raise ValueError('Expected one complete VCDIFF window')
    return b'\x05' + number(length) + number(offset + position) + number(size) + body


def encode(exe, source, target, work):
    delta = bytearray(HEADER)
    source_size = source.stat().st_size
    with source.open('rb') as original, target.open('rb') as translated:
        # Only the ISO directory changes in the first part. The complete
        # decoded image is checked before the patch can be saved.
        delta += delta_window(exe, 0, original.read(WINDOW), translated.read(WINDOW), work)
        while translated.tell() < source_size:
            pos = translated.tell()
            delta += copy_window(pos, translated.read(min(WINDOW, source_size - pos)))
        for name in ('RPK.BIN', 'SLUS_214.45'):
            old, new = find(source, name), find(target, name)
            if translated.tell() != new.extent * SECTOR:
                raise ValueError('Unexpected ISO layout')
            total = (new.size + SECTOR - 1) // SECTOR * SECTOR
            print(name, total, flush=True)
            for start in range(0, total, WINDOW):
                # Allow for growth of event files and alignment in the new RPK.
                left = max(0, start - max(0, total - old.size) - WINDOW // 4)
                right = min(old.size, start + WINDOW + WINDOW // 4)
                offset = old.extent * SECTOR + left
                original.seek(offset)
                delta += delta_window(exe, offset, original.read(right - left),
                                      translated.read(min(WINDOW, total - start)), work)
        if translated.tell() != target.stat().st_size:
            raise ValueError('Unexpected trailing data')
    return delta


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original', type=Path)
    parser.add_argument('translated', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--xdelta', default='xdelta3')
    args = parser.parse_args()
    os.environ.pop('XDELTA', None)
    if args.output.exists():
        raise FileExistsError(args.output)
    for path, expected in [(args.original, BASE), (args.translated, TARGET)]:
        with path.open('rb') as stream:
            if hashlib.file_digest(stream, 'sha256').hexdigest() != expected:
                raise ValueError(f'Unexpected SHA-256: {path.name}')
        print('SHA-256 OK', path.name, flush=True)
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        data = encode(args.xdelta, args.original, args.translated, work)
        patch = work / 'check.xdelta'
        patch.write_bytes(data)
        print('Decoding', len(data), 'bytes', flush=True)
        with subprocess.Popen([args.xdelta, '-d', '-D', '-R', '-c', '-s', args.original,
                               patch], stdout=subprocess.PIPE) as proc:
            digest = hashlib.file_digest(proc.stdout, 'sha256').hexdigest()
        if proc.returncode or digest != TARGET:
            raise ValueError(f'Decoded SHA-256: {digest} (exit {proc.returncode})')
        with args.output.open('xb') as out:
            out.write(data)
        print('Decoded ISO', digest)
        print('Patch', hashlib.sha256(data).hexdigest())


if __name__ == '__main__':
    main()
