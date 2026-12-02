"""Apply the PR426 capture patch to an OFFLINE COPY of the audited source."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source_copy', type=Path)
    args = parser.parse_args()
    root = args.source_copy.resolve(strict=True)
    here = Path(__file__).resolve().parent
    expected = json.loads((here / 'source_hashes.json').read_text())
    for name, metadata in expected.items():
        path = root / 'realsense2_camera' / 'src' / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != metadata['sha256']:
            parser.error('source hash mismatch: ' + name + '; no files changed')
    target = root / 'realsense2_camera' / 'include' / 'motus_capture.h'
    if target.exists():
        parser.error('capture header already exists; no files changed')
    patches = [str(here / (name + '.patch')) for name in expected]
    subprocess.run(['git', 'apply', '--no-index', '--check', *patches], cwd=root, check=True)
    subprocess.run(['git', 'apply', '--no-index', *patches], cwd=root, check=True)
    shutil.copyfile(here / 'motus_capture.h', target)
    print('Applied to offline copy; default disabled. No services started.')


if __name__ == '__main__':
    main()

