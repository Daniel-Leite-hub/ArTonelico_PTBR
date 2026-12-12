import io
from pathlib import Path
import unittest
from unittest.mock import patch
import zlib

import aplicador
from tools import build_undub_xdelta as xd


class ReleaseTests(unittest.TestCase):
    def test_vcdiff_numbers_above_two_gib(self):
        for n in (0, 127, 128, 16383, 16384, 3110580224, 3324880896):
            self.assertEqual(n, xd.read_number(io.BytesIO(xd.number(n))))
        self.assertEqual(bytes([129, 0]), xd.number(128))

    def test_copy_window_carries_adler_and_source_position(self):
        data = b'AT1' * 1024
        stream = io.BytesIO(xd.copy_window(3000000000, data))
        self.assertEqual(bytes([5]), stream.read(1))
        self.assertEqual(len(data), xd.read_number(stream))
        self.assertEqual(3000000000, xd.read_number(stream))
        size = xd.read_number(stream)
        self.assertEqual(size, len(stream.getvalue()) - stream.tell())
        self.assertEqual(len(data), xd.read_number(stream))
        self.assertEqual(bytes([0, 0, 3, 1]), stream.read(4))
        self.assertEqual(zlib.adler32(data), int.from_bytes(stream.read(4), 'big'))
        self.assertEqual(bytes([19]), stream.read(1))
        self.assertEqual(len(data), xd.read_number(stream))
        self.assertEqual(bytes([0]), stream.read())

    def test_rebase_changes_only_the_source_position(self):
        data = b'AT1' * 20
        with patch.object(Path, 'write_bytes'), patch.object(
            xd.subprocess, 'check_output', return_value=xd.HEADER + xd.copy_window(20, data)
        ):
            result = xd.delta_window('xdelta3', 3000000000, data, data, Path('work'))
        self.assertEqual(xd.copy_window(3000000020, data), result)

    def test_malformed_encoder_output_is_rejected(self):
        with patch.object(Path, 'write_bytes'), patch.object(
            xd.subprocess, 'check_output', return_value=b'broken'
        ), self.assertRaises(ValueError):
            xd.delta_window('xdelta3', 0, b'a', b'b', Path('work'))

    def test_frozen_app_prefers_bundled_project(self):
        with patch.object(aplicador.sys, 'frozen', True, create=True), patch.object(
            aplicador, 'CURRENT_DIR', Path('bundle')
        ), patch.object(Path, 'is_file', return_value=True), patch.object(Path, 'stat') as stat:
            stat.return_value.st_size = 2000000
            self.assertEqual(Path('bundle/release'), aplicador.find_default_project().parent)
