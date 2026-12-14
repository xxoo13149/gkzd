#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local validation-only compatibility entry point."""
import argparse
import json
import os
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--build', action='store_true')
    parser.add_argument('--root', default=os.path.dirname(os.path.abspath(__file__)))
    parser.add_argument('--site', default=None, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.check:
        required = ('index.html', 'config.js', 'traces.js', 'build.py', 'sync_ima.py', 'DESIGN.md', 'SYNC.md')
        missing = [name for name in required if not os.path.isfile(os.path.join(args.root, name))]
        print(json.dumps({'ok': not missing, 'root': args.root, 'missing': missing}, ensure_ascii=False))
        return 0 if not missing else 1
    if args.build:
        sys.path.insert(0, args.root)
        import build
        _, stats = build.build()
        print(json.dumps({'ok': True, 'validated': os.path.join(args.root, '..', 'index.html'), 'stats': stats}, ensure_ascii=False))
        return 0
    parser.error('choose --check or --build')

if __name__ == '__main__':
    sys.exit(main())
