#!/usr/bin/env python3
import argparse

from lib.paths import store_dir
from lib.store import init_store
from lib.profile_store import init_profile


def main():
    parser = argparse.ArgumentParser(description="Initialize local IELTS v4.1 store.")
    parser.add_argument("--store-dir")
    parser.add_argument("--overwrite-profile", action="store_true")
    args = parser.parse_args()
    path = store_dir(args.store_dir)
    info = init_store(path)
    init_profile(path, overwrite=args.overwrite_profile)
    print("Initialized IELTS store")
    for key, value in info.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
