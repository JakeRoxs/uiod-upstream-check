from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from typing import cast
from zipfile import ZipFile

from scripts import package_mods


class TestPackageMods(TestCase):
    def test_package_variant_stores_mod_contents_at_archive_root(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            mod_dir = root / "Example Mod"
            interface_dir = mod_dir / "interface"
            interface_dir.mkdir(parents=True)
            _ = (mod_dir / "descriptor.mod").write_text('name="Example"\n', encoding="utf-8")
            _ = (interface_dir / "main.gui").write_text("gui data\n", encoding="utf-8")
            output_dir = root / "packages"
            config = {
                "display_name": "Example",
                "mod_path": "mods/Example",
            }
            (root / "mods").mkdir()
            _ = mod_dir.rename(root / "mods" / "Example")

            archive = package_mods.package_variant(
                "example",
                cast(package_mods.VariantConfig, cast(object, config)),
                output_dir,
                root,
            )

            with ZipFile(archive) as zip_file:
                self.assertEqual(
                    ["descriptor.mod", "interface/main.gui"],
                    sorted(zip_file.namelist()),
                )
                self.assertEqual('name="Example"\n', zip_file.read("descriptor.mod").decode())
