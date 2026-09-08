#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest

from screenshot_region import inspect_png, main, summarize_region
from windows_window_capture import encode_png


class RegionTests(unittest.TestCase):
    def test_uniform_region_is_not_a_product_pass(self):
        result = summarize_region((10, 10), (2, 3, 4, 5), lambda x, y: (25, 25, 25))
        self.assertEqual((result['observation'], result['foreground_pixels'],
                          result['foreground_bounds_inclusive'], result['product_assertion']),
                         ('uniform_within_threshold', 0, None, None))

    def test_foreground_cannot_be_called_blank(self):
        result = summarize_region((12, 12), (2, 3, 6, 5),
                                  lambda x, y: (190, 190, 190) if (x, y) in ((3, 5), (6, 6)) else (25, 25, 25))
        self.assertEqual((result['observation'], result['foreground_pixels'],
                          result['foreground_bounds_inclusive']), ('foreground_present', 2, [3, 5, 6, 6]))

    def test_other_regions_do_not_prove_terminal_content(self):
        result = summarize_region((12, 12), (0, 7, 6, 5),
                                  lambda x, y: (250, 250, 250) if y < 7 else (25, 25, 25))
        self.assertEqual(result['foreground_pixels'], 0)

    def test_threshold_is_explicit(self):
        pixels = lambda x, y: (58, 25, 25) if x == 0 else (25, 25, 25)
        self.assertEqual([summarize_region((5, 1), (0, 0, 5, 1), pixels, t)['foreground_pixels']
                          for t in (32, 33)], [1, 0])

    def test_coordinates_are_not_silently_clamped(self):
        for rect in ((-1, 0, 1, 1), (0, 0, 0, 1), (9, 0, 2, 1), (0, 9, 1, 2),
                     (0, 0, 1), (0, 0, 1.0, 1), (False, 0, 1, 1)):
            with self.subTest(rect=rect), self.assertRaises(ValueError):
                summarize_region((10, 10), rect, lambda x, y: (0, 0, 0))

    def test_region_resource_limit(self):
        with self.assertRaises(ValueError):
            summarize_region((2000, 2000), (0, 0, 2000, 2000), lambda x, y: (0, 0, 0))

    def test_invalid_threshold(self):
        for threshold in (-1, 256, 1.5, True):
            with self.subTest(threshold=threshold), self.assertRaises(ValueError):
                summarize_region((1, 1), (0, 0, 1, 1), lambda x, y: (0, 0, 0), threshold)

    def test_invalid_pixels(self):
        for pixel in ((0, 0), (0, 0, 0, 255), (-1, 0, 0), (256, 0, 0)):
            with self.subTest(pixel=pixel), self.assertRaises(ValueError):
                summarize_region((1, 1), (0, 0, 1, 1), lambda x, y: pixel)

    def test_region_hash_is_sensitive_to_pixel_positions(self):
        first = summarize_region((3, 1), (0, 0, 3, 1), lambda x, y: (200, 200, 200) if x == 0 else (25, 25, 25))
        second = summarize_region((3, 1), (0, 0, 3, 1), lambda x, y: (200, 200, 200) if x == 2 else (25, 25, 25))
        self.assertNotEqual(first['region_rgb_sha256'], second['region_rgb_sha256'])


@unittest.skipUnless(importlib.util.find_spec('PIL'), 'PNG integration tests need Pillow on inspection host')
class PngTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'screenshot.png'
        # Reuse the actual Windows screenshot encoder for a tiny opaque fixture.
        self.path.write_bytes(encode_png(3, 1, bytes([25, 25, 25, 0, 190, 190, 190, 0, 25, 25, 25, 0])))

    def test_actual_png_is_read_only(self):
        before = self.path.read_bytes()
        facts = inspect_png(self.path, (0, 0, 3, 1))
        self.assertEqual((facts['foreground_pixels'], facts['source_sha256'], self.path.read_bytes()),
                         (1, hashlib.sha256(before).hexdigest(), before))

    def test_receipt_cannot_overwrite_image(self):
        before = self.path.read_bytes()
        with self.assertRaises(FileExistsError):
            main([str(self.path), '--rect', '0,0,3,1', '--output', str(self.path)])
        self.assertEqual(self.path.read_bytes(), before)

    def test_transparency_is_not_silently_ignored(self):
        from PIL import Image
        Image.new('RGBA', (2, 2), (25, 25, 25, 0)).save(self.path)
        with self.assertRaisesRegex(ValueError, 'Transparent'):
            inspect_png(self.path, (0, 0, 2, 2))


if __name__ == '__main__':
    unittest.main()
