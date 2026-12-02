#!/usr/bin/env python3
"""Verify that the Git index contains only publishable paths."""
import os
import subprocess
import sys


def main():
    try:
        paths = subprocess.check_output(["git", "ls-files", "--cached", "-z"]).split(b"\0")
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"BLOCKED: could not read the Git index: {exc}", file=sys.stderr)
        return 1

    private = []
    for path in dict.fromkeys(paths):
        *directories, name = path.split(b"/")
        if directories[:1] == [b".github"]:
            directories = directories[1:]
        if name == b"TODO.md" or any(
            part.startswith(b".") or part in (b"_System", b"data") for part in directories
        ):
            private.append(path)
    if private:
        print("BLOCKED: private tooling paths in the Git index:", file=sys.stderr)
        for path in private:
            print(f"  {os.fsdecode(path)!r}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
