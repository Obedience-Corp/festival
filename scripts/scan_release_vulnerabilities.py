#!/usr/bin/env python3
"""Fail when a suite CLI would ship a known vulnerability that has a fix.

Builds the pinned CLIs with the Go version the release workflow selects from
fest/go.mod, then scans the binaries. The caller's own Go version is irrelevant,
so a newer local toolchain cannot hide an outdated release toolchain.
"""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
GOVULNCHECK = "golang.org/x/vuln/cmd/govulncheck@v1.11.0"
CLIS = (
    ("fest", "./cmd/fest"),
    ("camp", "./cmd/camp"),
    ("festival-installer", "./cmd/festival"),
)
TARGETS = (("linux", "amd64"), ("darwin", "arm64"), ("windows", "amd64"))


def release_toolchain(mod):
    """Mirror setup-go: the toolchain directive wins over the go directive."""
    return mod.get("Toolchain") or "go" + mod["Go"]


def decode_stream(text):
    decoder, position = json.JSONDecoder(), 0
    text = text.strip()
    while position < len(text):
        value, position = decoder.raw_decode(text, position)
        yield value
        while position < len(text) and text[position].isspace():
            position += 1


def findings(messages):
    """Map each vulnerability whose symbols are in the binary to (module, found, fixed)."""
    result = {}
    scanned = False
    for message in messages:
        scanned = scanned or "config" in message
        finding = message.get("finding")
        if finding and finding["trace"][0].get("function"):
            frame = finding["trace"][0]
            result[finding["osv"]] = (frame["module"], frame.get("version", ""), finding.get("fixed_version", ""))
    if not scanned:
        raise ValueError("govulncheck produced no scan output")
    return result


def output(*args, **kwargs):
    return subprocess.run(args, check=True, text=True, stdout=subprocess.PIPE, **kwargs).stdout


def main():
    toolchain = release_toolchain(json.loads(output("go", "mod", "edit", "-json", str(ROOT / "fest/go.mod"))))
    env = {**os.environ, "GOTOOLCHAIN": toolchain, "GOWORK": "off", "CGO_ENABLED": "0"}
    print(f"Release toolchain: {toolchain}", flush=True)
    failed = False
    with tempfile.TemporaryDirectory(prefix="festival-vulnerability-scan-") as directory:
        scanner_env = {**os.environ, "GOBIN": directory}
        subprocess.run(["go", "install", GOVULNCHECK], check=True, env=scanner_env)
        for component, package in CLIS:
            for goos, goarch in TARGETS:
                binary = str(Path(directory) / f"{component}-{goos}-{goarch}")
                subprocess.run(
                    ["go", "build", "-o", binary, package],
                    cwd=ROOT / component, check=True, env={**env, "GOOS": goos, "GOARCH": goarch},
                )
                scan = output(str(Path(directory) / "govulncheck"), "-mode", "binary", "-format", "json", binary)
                found = findings(decode_stream(scan))
                fixable = {osv: detail for osv, detail in found.items() if detail[2]}
                print(f"{component} {goos}/{goarch}: {len(fixable)} fixable, {len(found) - len(fixable)} without a fix", flush=True)
                for osv, (module, version, fixed) in sorted(found.items()):
                    print(f"  {osv}: {module} {version}, " + (f"fixed in {fixed}" if fixed else "no fix available"))
                failed = failed or bool(fixable)
    if failed:
        print(
            "ERROR: fixable vulnerabilities would ship. Update the module in its component, or raise the"
            " toolchain directive in the component go.mod files, then release the component.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
