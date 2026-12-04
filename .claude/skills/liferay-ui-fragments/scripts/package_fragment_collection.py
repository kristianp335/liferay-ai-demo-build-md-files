#!/usr/bin/env python3
"""
Packages Liferay fragment collections as ZIP files ready for import
via Site Builder > Page Fragments > Import in Liferay DXP.

Usage:
    python package_fragment_collection.py [fragments-dir]

fragments-dir (default: ./fragments) holds one folder per collection, each with a
collection.json. Zips are written to <fragments-dir>/build/<collection>.zip, with every
entry under the collection folder name (collection-name/fragments/..., collection-name/resources/...).
"""

import os
import sys
import zipfile
from pathlib import Path


def package_collections(base_dir):
    base_dir = Path(base_dir).resolve()
    if not base_dir.is_dir():
        sys.exit(f"Fragments folder not found: {base_dir}")

    build_dir = base_dir / "build"
    build_dir.mkdir(parents=True, exist_ok=True)

    for item in sorted(base_dir.iterdir()):
        if item.is_dir() and item.name != "build":
            col_json = item / "collection.json"
            if col_json.exists():
                zip_path = build_dir / f"{item.name}.zip"
                print(f"Packaging {item.name} -> {zip_path.name}...")
                with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
                    for root, dirs, files in os.walk(item):
                        # Skip hidden folders (.git, .idea, ...) and system/temp files
                        dirs[:] = [d for d in dirs if not d.startswith(".")]
                        files = [f for f in files if not f.startswith(".") and not f.endswith(".DS_Store")]
                        for file in files:
                            full_path = Path(root) / file
                            # Relative path from base_dir so the top-level folder is the collection name
                            rel_path = full_path.relative_to(base_dir)
                            zipf.write(full_path, rel_path)
                print(f"Successfully created {zip_path} ({zip_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    package_collections(sys.argv[1] if len(sys.argv) > 1 else "fragments")
