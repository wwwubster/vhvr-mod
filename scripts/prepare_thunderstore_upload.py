"""Puts the Thunderstore README and a changelog built from the GitHub releases into a release zip.

Usage: prepare_thunderstore_upload.py --zip in.zip --tag v0.13.1 --releases releases.json --readme README.md --out out.zip
"""

import argparse
import json
import re
import zipfile
from pathlib import Path

PACKAGE_NAME = "VHVR_Fork"
REQUIRED_FILES = ["manifest.json", "icon.png", "plugins/ValheimVRMod.dll"]
REPLACED_FILES = {"README.md", "CHANGELOG.md"}


def parse_version(tag):
    match = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", tag)
    return tuple(int(part) for part in match.groups()) if match else None


def build_changelog(releases, version):
    entries = []
    for release in releases:
        release_version = parse_version(release["tag_name"])
        if release["draft"] or release["prerelease"] or release_version is None or release_version > version:
            continue
        heading = "## " + ".".join(map(str, release_version)) + " (" + release["published_at"][:10] + ")"
        notes = (release["body"] or "").replace("\r\n", "\n").strip()
        entries.append((release_version, heading + "\n\n" + notes + "\n"))
    if not any(entry_version == version for entry_version, _ in entries):
        raise SystemExit("No published GitHub release matches the tag.")
    return "# Changelog\n\n" + "\n".join(text for _, text in sorted(entries, reverse=True))


def check_package(package, version):
    missing = [name for name in REQUIRED_FILES if name not in package.namelist()]
    if missing:
        raise SystemExit("The zip is missing: " + ", ".join(missing))
    manifest = json.loads(package.read("manifest.json").decode("utf-8-sig"))
    if manifest["name"] != PACKAGE_NAME:
        raise SystemExit("Unexpected package name: " + manifest["name"])
    if parse_version(manifest["version_number"]) != version:
        raise SystemExit("The tag does not match the manifest version " + manifest["version_number"])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--zip", required=True, type=Path)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--releases", required=True, type=Path)
    parser.add_argument("--readme", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()

    version = parse_version(args.tag)
    if version is None:
        raise SystemExit("The tag must look like v1.2.3: " + args.tag)
    changelog = build_changelog(json.loads(args.releases.read_text(encoding="utf-8")), version)

    with zipfile.ZipFile(args.zip) as source:
        check_package(source, version)
        with zipfile.ZipFile(args.out, "w", zipfile.ZIP_DEFLATED) as out:
            for item in source.infolist():
                if item.filename not in REPLACED_FILES:
                    out.writestr(item, source.read(item))
            out.writestr("README.md", args.readme.read_text(encoding="utf-8-sig"))
            out.writestr("CHANGELOG.md", changelog)
    print("Wrote " + str(args.out))


if __name__ == "__main__":
    main()
