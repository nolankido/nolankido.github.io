"""Build a deterministic offline preview from the four reviewed Git blobs."""
import argparse
import hashlib
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent.parent
EXPECTED = {
    'turn25-workflow-economics/calculator.html': 'af9d36024e8b2243cc5317c8728248e9677d02ab',
    'turn26-investment-analysis/scenarios.html': 'a417433aa85a6d625baeab7dc1bfd3267955c483',
    'turn27-investment-risk/risk.html': 'fa68df216515610fa0672e73350e8532fc0a649e',
    'turn28-decision-center/index.html': '738bb04533b2cb555ac31a61f985dce7a38a9ae2',
}
README = '''AI Investment Decision Center | Turn 30 staged offline preview

1. Extract the entire ZIP into a folder. Keep its four subfolders together.
2. Open turn28-decision-center/index.html in a browser with JavaScript enabled.
3. Follow the calculator links, record assumptions manually, and return to the decision worksheet.

No account, automatic network requests, storage or analytics are used by the pages.
The external reading links require an internet connection only if selected.
All figures are illustrative; unknown or failed quality is a hold, and assumed quality is not approval.
Do not enter confidential records. These pages do not save or transfer inputs.
This is a staged preview, not a deployed or fully qualified site release.
SHA256SUMS.txt verifies the four exact reviewed HTML files.
'''


def build(output):
    files = {}
    for path, expected in EXPECTED.items():
        data = (ROOT / path).read_bytes()
        actual = hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()
        if actual != expected:
            raise RuntimeError(f'Unreviewed bytes: {path} ({actual})')
        files[path] = data
    manifest = ''.join(f'{hashlib.sha256(data).hexdigest()}  {path}\n' for path, data in sorted(files.items()))
    files.update({'README.txt': README.encode(), 'SHA256SUMS.txt': manifest.encode()})
    with ZipFile(output, 'w', compression=ZIP_DEFLATED, compresslevel=9) as z:
        for path, data in sorted(files.items()):
            info = ZipInfo(path, (2026, 12, 5, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(output) as z:
        if z.testzip() is not None or set(z.namelist()) != set(files) or any(z.read(p) != b for p, b in files.items()):
            raise RuntimeError('Archive verification failed')
    print(f'PASS: {len(EXPECTED)} reviewed HTML blobs; {len(files)} ZIP entries')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    build(parser.parse_args().output)
