#!/usr/bin/env python3
"""Prepare a rights-approved portrait locally; never publish or modify the source.

Requires Pillow (with WebP support). Review the exact source and all derivatives
before publication; this tool verifies an approval record, not legal ownership.
"""
from __future__ import annotations
import argparse
import hashlib
import io
import json
import re
from pathlib import Path
import sys
from PIL import Image, ImageOps, ImageCms

WIDTHS = (320, 640, 960)
MAX_PIXELS = 60_000_000
BUDGET = 250_000


def prepare(source: Path, approval: Path, output: Path) -> dict:
    raw = source.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    record = json.loads(approval.read_text(encoding='utf-8'))
    if not isinstance(record, dict) or record.get('approved') is not True or record.get('source_sha256') != digest or record.get('use') != 'nolankido.com author portrait':
        raise ValueError('Exact source hash and explicit website portrait approval required')
    slug = record.get('slug')
    if not isinstance(slug, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug) or len(slug) > 60:
        raise ValueError('Use a short lowercase asset slug')
    if output.exists():
        raise ValueError('Choose a new output directory; existing files are not overwritten')
    with Image.open(io.BytesIO(raw)) as original:
        if original.format not in {'JPEG', 'PNG', 'WEBP'} or getattr(original, 'n_frames', 1) != 1:
            raise ValueError('Use one still JPEG, PNG or WebP; export HEIC first')
        if original.width * original.height > MAX_PIXELS:
            raise ValueError('Source exceeds 60 megapixels')
        oriented = ImageOps.exif_transpose(original)
        if 'A' in oriented.getbands() or 'transparency' in oriented.info:
            raise ValueError('Use an opaque photograph')
        if oriented.info.get('icc_profile'):
            try:
                converted = ImageCms.profileToProfile(oriented, io.BytesIO(oriented.info['icc_profile']), ImageCms.createProfile('sRGB'), outputMode='RGB')
            except Exception as exc:
                raise ValueError('Export an sRGB photograph and retry') from exc
        elif oriented.mode in {'RGB', 'L'}:
            converted = oriented.convert('RGB')
        else:
            raise ValueError('Export an RGB/sRGB photograph and retry')
        # Copy pixels into a new image rather than propagating EXIF, IPTC, XMP,
        # source filenames, or GPS metadata into public derivatives.
        clean = Image.new('RGB', converted.size)
        clean.paste(converted)
    w, h = clean.size
    if min(w, h) < 320 or max(w, h) / min(w, h) > 2.0:
        raise ValueError('Select a reasonably framed photo with at least 320 pixels per side')
    limit = min(w, 960, max(1, (1800*w)//h))
    widths = sorted({min(width, limit) for width in WIDTHS})
    files = []
    encoded = []
    for width in widths:
        height = min(h, max(1, round(h * width / w)))
        resized = clean.resize((width, height), Image.Resampling.LANCZOS) if (width,height) != clean.size else clean
        for fmt, ext in (('WEBP','webp'),('JPEG','jpg')):
            for quality in (88, 82, 76, 70):
                buffer = io.BytesIO()
                options = {'quality': quality}
                if fmt == 'JPEG': options.update(optimize=True, progressive=True)
                else: options.update(method=4)
                resized.save(buffer, format=fmt, **options)
                data = buffer.getvalue()
                if len(data) <= BUDGET: break
            else:
                raise ValueError('Image exceeds byte budget at minimum quality; choose another source')
            filename = f'{slug}-{width}.{ext}'
            with Image.open(io.BytesIO(data)) as check:
                if check.size != (width,height) or check.getexif() or any(x in check.info for x in ('exif','xmp','icc_profile','photoshop')):
                    raise ValueError('Derivative dimension or metadata check failed')
            files.append({'file':filename,'width':width,'height':height,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'quality':quality})
            encoded.append((filename,data))
    # Write only after all derivatives pass validation. Output outside the repo.
    output.mkdir(parents=True, exist_ok=False)
    for filename,data in encoded:
        (output/filename).write_bytes(data)
    receipt = {'source_sha256':digest,'source_oriented_width':w,'source_oriented_height':h,'use':record['use'],'status':'prepared; human review and publication approval still required','files':files,'limits':'No crop, no upscaling, no generated portrait, no automatic repository update. Pixel content can itself reveal private details.'}
    (output/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    return receipt


def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--approval',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    try:
        result=prepare(args.source,args.approval,args.output)
    except (OSError,ValueError,TypeError) as exc:
        print(f'Not prepared: {exc}',file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
