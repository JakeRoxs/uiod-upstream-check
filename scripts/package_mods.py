import argparse
import json
from pathlib import Path
import re
from typing import TypedDict, cast
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "variants.json"


class VariantConfig(TypedDict):
    display_name: str
    mod_path: str


Manifest = dict[str, VariantConfig]


def load_manifest(path: Path) -> Manifest:
    with path.open(encoding="utf-8") as manifest_file:
        raw = cast(object, json.load(manifest_file))
    if not isinstance(raw, dict):
        raise ValueError(f"Manifest must be a JSON object: {path}")

    manifest: Manifest = {}
    for variant, raw_config in cast(dict[object, object], raw).items():
        if not isinstance(variant, str) or not isinstance(raw_config, dict):
            raise ValueError(f"Invalid variant entry: {variant}.")
        config = cast(dict[str, object], raw_config)
        mod_path = config.get("mod_path")
        display_name = config.get("display_name")
        if not isinstance(mod_path, str) or not isinstance(display_name, str):
            raise ValueError(f"Variant {variant} must define string display_name and mod_path fields.")
        manifest[variant] = {"display_name": display_name, "mod_path": mod_path}
    return manifest


def package_variant(
    variant: str,
    config: VariantConfig,
    output_dir: Path,
    repo_root: Path = ROOT,
) -> Path:
    mod_dir = repo_root / config["mod_path"]
    if not mod_dir.is_dir():
        raise FileNotFoundError(f"Mod directory not found for {variant}: {mod_dir}")

    files = sorted(path for path in mod_dir.rglob("*") if path.is_file())
    if not files or not (mod_dir / "descriptor.mod").is_file():
        raise ValueError(f"Mod directory must contain files and descriptor.mod: {mod_dir}")

    output_dir.mkdir(parents=True, exist_ok=True)
    archive = output_dir / f"{variant}-mp-spacebar-pause.zip"
    with ZipFile(archive, "w", compression=ZIP_DEFLATED) as zip_file:
        for file_path in files:
            zip_file.write(file_path, file_path.relative_to(mod_dir).as_posix())
    return archive


def package_all(
    manifest: Manifest,
    output_dir: Path,
    repo_root: Path = ROOT,
) -> list[Path]:
    return [
        package_variant(variant, config, output_dir, repo_root)
        for variant, config in sorted(manifest.items())
    ]


def release_version_label(manifest: Manifest, repo_root: Path = ROOT) -> str:
    stellaris_versions: set[str] = set()
    upstream_versions: set[str] = set()
    for variant, config in manifest.items():
        descriptor = repo_root / config["mod_path"] / "descriptor.mod"
        if not descriptor.is_file():
            raise FileNotFoundError(f"Mod descriptor not found for {variant}: {descriptor}")
        content = descriptor.read_text(encoding="utf-8-sig")
        for field, versions in (
            ("supported_version", stellaris_versions),
            ("version", upstream_versions),
        ):
            match = re.search(rf'^\s*{field}\s*=\s*"([^"]+)"', content, re.MULTILINE)
            if match is None:
                raise ValueError(f"Mod descriptor is missing {field}: {descriptor}")
            versions.add(match.group(1))

    return (
        f"Stellaris {', '.join(sorted(stellaris_versions))} / "
        f"UIOD upstream {', '.join(sorted(upstream_versions))}"
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create installable mod ZIP packages.")
    _ = parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    _ = parser.add_argument("--output-dir", type=Path, default=ROOT / "dist")
    _ = parser.add_argument(
        "--release-version-label",
        action="store_true",
        help="Print the Stellaris and upstream versions found in the mod descriptors.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    manifest = load_manifest(cast(Path, args.manifest))
    if cast(bool, args.release_version_label):
        print(release_version_label(manifest))
    else:
        output_dir = cast(Path, args.output_dir)
        for archive in package_all(manifest, output_dir):
            print(archive)


if __name__ == "__main__":
    main()
