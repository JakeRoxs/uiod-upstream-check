import argparse
import json
from pathlib import Path
import re
import sys
from typing import cast


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "variants.json"
DESCRIPTOR_NAME = "descriptor.mod"
VariantConfig = dict[str, str]
Manifest = dict[str, VariantConfig]


def load_manifest(path: Path) -> Manifest:
    with path.open(encoding="utf-8") as manifest_file:
        return cast(Manifest, json.load(manifest_file))


def descriptor_path(root: Path, config: dict[str, str]) -> Path:
    return root / config["workshop_id"] / DESCRIPTOR_NAME


def managed_paths(manifest: Manifest) -> list[Path]:
    return [Path(config["mod_path"]) / DESCRIPTOR_NAME for config in manifest.values()]


def update_descriptor(source: Path, target: Path) -> None:
    source_text = source.read_text(encoding="utf-8-sig")
    target_text = target.read_text(encoding="utf-8-sig")

    for field in ("version", "supported_version"):
        match = re.search(rf'^\s*{field}\s*=\s*"([^"]+)"', source_text, re.MULTILINE)
        if match is None:
            raise ValueError(f"Upstream descriptor is missing {field}: {source}")
        value = match.group(1)
        target_pattern = re.compile(rf'^(\s*{field}\s*=\s*)"([^"]+)"', re.MULTILINE)
        target_text, replacements = target_pattern.subn(rf'\g<1>"{value}"', target_text, count=1)
        if replacements != 1:
            raise ValueError(f"Generated descriptor is missing {field}: {target}")

    _ = target.write_text(target_text, encoding="utf-8", newline="\n")


def update_all(manifest: Manifest, workshop_root: Path) -> int:
    try:
        for config in manifest.values():
            source = descriptor_path(workshop_root, config)
            target = ROOT / config["mod_path"] / DESCRIPTOR_NAME
            if not source.is_file():
                raise FileNotFoundError(f"Upstream descriptor not found: {source}")
            if not target.is_file():
                raise FileNotFoundError(f"Generated descriptor not found: {target}")
            update_descriptor(source, target)
            print(f"Updated version fields in {target.relative_to(ROOT)}.")
    except (FileNotFoundError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Refresh generated mod descriptor version fields.")
    _ = parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    _ = parser.add_argument("--workshop-root", type=Path)
    _ = parser.add_argument("--list-managed-paths", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    manifest_path = cast(Path, args.manifest)
    manifest = load_manifest(manifest_path)
    if cast(bool, args.list_managed_paths):
        for path in managed_paths(manifest):
            print(path.as_posix())
        return 0
    workshop_root = cast(Path | None, args.workshop_root)
    if workshop_root is None:
        print("--workshop-root is required unless --list-managed-paths is used.", file=sys.stderr)
        return 2
    return update_all(manifest, workshop_root)


if __name__ == "__main__":
    raise SystemExit(main())
