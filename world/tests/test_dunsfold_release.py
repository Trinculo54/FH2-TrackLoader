import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile

from build_dunsfold_garage import OUTDOOR_ROOM, update_visit
from build_dunsfold_release import build, prepare_entrance
from build_visit import xml_bytes


class DunsfoldReleaseTests(unittest.TestCase):
    def test_direct_entrance_produces_garage_without_studio_flow(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            stock = root / "EntityModel.zip"
            with zipfile.ZipFile(stock, "w") as archive:
                archive.writestr("Templates/templates_locations.xml",
                                 '<entity_templates><entity_template name="activation_location_festival" />'
                                 '</entity_templates>')
            group = "trackloadercps"
            entities = ET.Element("entity_group")
            prepare_entrance(entities, group, -0.297269, stock)
            with self.assertRaisesRegex(ValueError, "already contains"):
                prepare_entrance(entities, group, -0.297269, stock)
            flow = ET.Element("stategroup", id=group)
            ET.SubElement(flow, "state", id="enter")
            visit = root / "visit"
            rows = []
            for name, element in ((f"stateflow\\{group}.xml", flow),
                                  (f"EntityModel\\entities_{group}_native_race.xml", entities)):
                data = xml_bytes(element)
                path = visit / "mediaoverride" / Path(*name.split("\\"))
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
                rows.append({"media_path": name, "bytes": len(data),
                             "sha256": hashlib.sha256(data).hexdigest()})
            (visit / "visit.json").write_text(json.dumps({
                "media_name": "TopGearCPS", "lifecycle_namespace": group, "files": rows}))
            (visit / "media.catalog").write_text("previous")
            update_visit(root, OUTDOOR_ROOM, outdoor=True)
            result = ET.parse(visit / "mediaoverride" / "EntityModel" /
                              f"entities_{group}_native_race.xml").getroot()
            entrance = result.find("entity[@id='topgear_studio_outpost']")
            self.assertEqual(entrance.get("template"), "activation_location_festival")
            self.assertEqual(entrance.find(
                "property[@component='activation_state_machine'][@id='TargetFlow']").get("value"),
                group + ".dunsfold_garage")
            self.assertEqual(entrance.find("property[@component='prompt'][@id='SpawnTriggerZone']").get("value"),
                             "true")
            final_flow = ET.parse(visit / "mediaoverride" / "stateflow" / f"{group}.xml").getroot()
            self.assertIsNotNone(final_flow.find("state[@id='dunsfold_garage']"))
            self.assertIsNone(final_flow.find("state[@id='studio_outpost']"))

    def test_output_must_not_overlap_either_input(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source, stock = root / "source", root / "stock"
            source.mkdir()
            stock.mkdir()
            for output in (source / "output", stock / "output", root):
                with self.subTest(output=output), self.assertRaisesRegex(ValueError, "new separate directory"):
                    build(source, stock, output)


if __name__ == "__main__":
    unittest.main()
