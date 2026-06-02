#!/usr/bin/env python3
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMANDS = {
    "init": "init_store.py",
    "profile": "profile.py",
    "save": "save_event.py",
    "plan": "plan.py",
    "report": "report.py",
    "validate": "validate_store.py",
    "export": "export_events.py"
}


def usage():
    print("Usage: ielts.py [--store-dir PATH] <init|profile|save|plan|report|validate|export> [args...]")
    print("Examples:")
    print("  python ielts.py init --store-dir ~/.ielts")
    print("  python ielts.py profile update --target-writing 7.0")
    print("  python ielts.py plan today --minutes 90")


def extract_store_dir(argv):
    out = []
    store = None
    i = 0
    while i < len(argv):
        if argv[i] == "--store-dir":
            if i + 1 >= len(argv):
                raise SystemExit("--store-dir requires a value")
            store = argv[i + 1]
            i += 2
        else:
            out.append(argv[i])
            i += 1
    return store, out


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in {"-h", "--help"}:
        usage()
        return 0 if argv else 2
    store, cleaned = extract_store_dir(argv)
    if not cleaned:
        usage()
        return 2
    cmd, rest = cleaned[0], cleaned[1:]
    script = COMMANDS.get(cmd)
    if not script:
        print(f"Unknown command: {cmd}", file=sys.stderr)
        usage()
        return 2
    script_args = []
    if store:
        script_args.extend(["--store-dir", store])
    script_args.extend(rest)
    return subprocess.call([sys.executable, str(HERE / script)] + script_args)


if __name__ == "__main__":
    sys.exit(main())
