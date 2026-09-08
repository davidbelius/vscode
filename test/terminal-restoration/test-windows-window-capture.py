#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
import base64
import json
import struct
import unittest
import zlib

from windows_window_capture import decode_scope, encode_png


class CaptureTests(unittest.TestCase):
    def test_invalid_scope_is_rejected_without_windows_access(self):
        for value in ('not base64', base64.b64encode(b'{}').decode(),
                      base64.b64encode(json.dumps({'pid': -1, 'created': 1, 'app': 'a', 'profile': 'b'}).encode()).decode()):
            with self.subTest(value=value), self.assertRaises(ValueError):
                decode_scope(value)

    def test_valid_scope_remains_exact_data(self):
        expected = {'pid': 42, 'created': 123, 'app': 'C:/test/Code.exe', 'profile': 'C:/test/profile'}
        self.assertEqual(decode_scope(base64.b64encode(json.dumps(expected).encode()).decode()), expected)

    def test_png_encodes_top_down_bgra_pixels_without_alpha(self):
        # Two rows: red/green, blue/white. Alpha from GDI is unspecified.
        bgra = bytes([0, 0, 255, 0, 0, 255, 0, 9, 255, 0, 0, 0, 255, 255, 255, 0])
        data = encode_png(2, 2, bgra)
        self.assertEqual(data[:8], b'\x89PNG\r\n\x1a\n')
        offset = 8; chunks = {}
        while offset < len(data):
            length = struct.unpack('>I', data[offset:offset + 4])[0]
            kind = data[offset + 4:offset + 8]; payload = data[offset + 8:offset + 8 + length]
            self.assertEqual(struct.unpack('>I', data[offset + 8 + length:offset + 12 + length])[0], zlib.crc32(kind + payload))
            chunks[kind] = payload; offset += length + 12
        self.assertEqual(struct.unpack('>IIBBBBB', chunks[b'IHDR']), (2, 2, 8, 2, 0, 0, 0))
        self.assertEqual(zlib.decompress(chunks[b'IDAT']), b'\0\xff\0\0\0\xff\0\0\0\0\xff\xff\xff\xff')

    def test_bad_pixel_dimensions_fail(self):
        for width, height, data in ((0, 2, b''), (2, 2, b'bad'), (100000, 100000, b'')):
            with self.subTest(width=width, height=height), self.assertRaises(ValueError):
                encode_png(width, height, data)


if __name__ == '__main__':
    unittest.main()
