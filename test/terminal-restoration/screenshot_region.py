#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
"""Read-only screenshot evidence: quantify an explicit original-pixel region.

Foreground is not an OCR or product-pass assertion. It prevents treating
visible content as an empty region without examining that content. Pillow is
needed only on the inspection host (available in ArchSurface's system Python).
"""
import argparse
from collections import Counter
import hashlib
import io
import json
from pathlib import Path


def summarize_region(size, rect, pixel_at, threshold=32):
    if (len(rect) != 4 or any(type(n) is not int for n in rect)
            or type(threshold) is not int or not 0 <= threshold <= 255):
        raise ValueError('Expected integer x,y,width,height and threshold 0..255')
    x, y, width, height = rect
    if (x < 0 or y < 0 or width <= 0 or height <= 0
            or x + width > size[0] or y + height > size[1]
            or width * height > 2_000_000):
        raise ValueError('Region must be inside the image and at most two million pixels')
    pixels = [tuple(pixel_at(px, py)) for py in range(y, y + height)
              for px in range(x, x + width)]
    if any(len(p) != 3 or any(type(c) is not int or not 0 <= c <= 255 for c in p) for p in pixels):
        raise ValueError('Expected opaque RGB pixels')
    background, background_count = Counter(pixels).most_common(1)[0]
    foreground = [i for i, p in enumerate(pixels)
                  if max(abs(a - b) for a, b in zip(p, background)) > threshold]
    bounds = None
    if foreground:
        xs = [x + i % width for i in foreground]
        ys = [y + i // width for i in foreground]
        bounds = [min(xs), min(ys), max(xs), max(ys)]
    return {
        'image_size': list(size), 'rect_xywh': list(rect),
        'background_rgb': list(background), 'background_fraction': background_count / len(pixels),
        'contrast_threshold': threshold, 'foreground_pixels': len(foreground),
        'foreground_bounds_inclusive': bounds,
        'region_rgb_sha256': hashlib.sha256(bytes(c for p in pixels for c in p)).hexdigest(),
        'observation': 'foreground_present' if foreground else 'uniform_within_threshold',
        'product_assertion': None,
    }


def inspect_png(path, rect, threshold=32):
    from PIL import Image
    path = Path(path)
    if path.stat().st_size > 64 * 1024 * 1024:
        raise ValueError('Screenshot exceeds the 64 MiB inspection limit')
    data = path.read_bytes()
    if len(data) > 64 * 1024 * 1024:
        raise ValueError('Screenshot exceeds the 64 MiB inspection limit')
    with Image.open(io.BytesIO(data)) as original:
        if original.format != 'PNG' or original.width * original.height > 24_000_000:
            raise ValueError('Expected a PNG screenshot of at most 24 million pixels')
        rgba = original.convert('RGBA')
        if rgba.getextrema()[3] != (255, 255):
            raise ValueError('Transparent screenshots require explicit compositing evidence')
        image = rgba.convert('RGB')
        facts = summarize_region(image.size, rect, lambda x, y: image.getpixel((x, y)), threshold)
    return {'file': str(path.absolute()), 'source_sha256': hashlib.sha256(data).hexdigest(), **facts}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image', type=Path)
    parser.add_argument('--rect', required=True, help='x,y,width,height in ORIGINAL image pixels')
    parser.add_argument('--threshold', type=int, default=32)
    parser.add_argument('--output', type=Path, help='Optional NEW JSON receipt; never overwrites a file')
    args = parser.parse_args(argv)
    try:
        rect = tuple(int(n) for n in args.rect.split(','))
        facts = inspect_png(args.image, rect, args.threshold)
    except (OSError, ImportError, ValueError) as error:
        parser.error(str(error))
    result = json.dumps(facts, indent=2) + '\n'
    if args.output:
        with args.output.open('x', encoding='utf-8') as stream:
            stream.write(result)
    print(result, end='')


if __name__ == '__main__':
    main()
