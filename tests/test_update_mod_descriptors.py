from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from scripts import update_mod_descriptors


class TestUpdateModDescriptors(TestCase):
    def test_update_descriptor_changes_only_version_fields(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "upstream.mod"
            target = Path(directory) / "generated.mod"
            _ = source.write_text('version="4.6.*"\nsupported_version="v4.6.*"\n', encoding="utf-8")
            _ = target.write_text(
                'name="Generated Mod"\nversion="4.4.*"\nsupported_version="v4.4.*"\nremote_file_id="123"\n',
                encoding="utf-8",
            )

            update_mod_descriptors.update_descriptor(source, target)

            self.assertEqual(
                target.read_text(encoding="utf-8"),
                'name="Generated Mod"\nversion="4.6.*"\nsupported_version="v4.6.*"\nremote_file_id="123"\n',
            )

    def test_update_descriptor_rejects_missing_upstream_field(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "upstream.mod"
            target = Path(directory) / "generated.mod"
            _ = source.write_text('version="4.6.*"\n', encoding="utf-8")
            _ = target.write_text('version="4.4.*"\nsupported_version="v4.4.*"\n', encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "missing supported_version"):
                update_mod_descriptors.update_descriptor(source, target)
