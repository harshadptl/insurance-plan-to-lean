#!/usr/bin/env python3
import subprocess
import sys
import re

def verify_lean_file(filepath: str) -> int:
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
    except FileNotFoundError:
        print(f"ERROR: File not found: {filepath}")
        return 1

    # Reject incomplete proofs
    if re.search(r"\bsorry\b", content):
        print("VALIDATION FAILED: File contains 'sorry'. All proofs must be complete.")
        return 1

    # Run Lean 4 compiler (uses lake env if inside a Lake project, falls back to lean)
    cmd = ["lake", "env", "lean", filepath]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    except FileNotFoundError:
        result = subprocess.run(["lean", filepath], capture_output=True, text=True, timeout=60)

    if result.returncode == 0 and not result.stderr.strip():
        print(f"SUCCESS: {filepath} compiled and verified with zero errors.")
        return 0
    else:
        print("COMPILATION FAILED:")
        if result.stdout:
            print(result.stdout.strip())
        if result.stderr:
            print(result.stderr.strip())
        return 1

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 verify_lean.py <file.lean>")
        sys.exit(1)
    sys.exit(verify_lean_file(sys.argv[1]))
