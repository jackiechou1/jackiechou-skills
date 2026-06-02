#!/usr/bin/env python3
import argparse
from pathlib import Path
import zipfile


def main():
    parser = argparse.ArgumentParser(description='Zip a runtime project folder for handoff.')
    parser.add_argument('project_dir')
    parser.add_argument('--out', default='runtime-project.zip')
    args = parser.parse_args()

    project_dir = Path(args.project_dir)
    out = Path(args.out)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zf:
        for path in project_dir.rglob('*'):
            if path.is_file():
                zf.write(path, path.relative_to(project_dir.parent))
    print(out)


if __name__ == '__main__':
    main()
