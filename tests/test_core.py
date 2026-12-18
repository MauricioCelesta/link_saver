"""Pruebas sin ventana: base de datos, validación, importación/exportación, textos."""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
import database
import translations


class DbTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "t.db")
        self.db = database.LinkDatabase(self.path)

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()


class TestCrud(DbTestCase):
    def test_add_get_update_delete(self):
        i = self.db.add("  Uno ", " https://a.com ", " desc ")
        self.assertEqual(
            self.db.get(i),
            {"id": i, "name": "Uno", "link": "https://a.com", "description": "desc"},
        )
        self.db.update(i, "Dos", "https://b.com", "")
        self.assertEqual(self.db.get(i)["name"], "Dos")
        self.db.delete(i)
        self.assertIsNone(self.db.get(i))

    def test_description_optional_and_sorted(self):
        self.db.add("beta", "x")
        self.db.add("Alfa", "y")
        self.assertEqual([l["name"] for l in self.db.list_all()], ["Alfa", "beta"])

    def test_persists_in_file(self):
        self.db.add("a", "b")
        db2 = database.LinkDatabase(self.path)
        self.assertEqual(len(db2.list_all()), 1)
        db2.close()

    def test_rejects_empty(self):
        with self.assertRaises(ValueError):
            self.db.add("  ", "x")


class TestValidation(unittest.TestCase):
    def test_cases(self):
        v = database.validate_link
        self.assertEqual(v("a", "b"), [])
        self.assertEqual(v("", "b"), ["name"])
        self.assertEqual(v("a", ""), ["link"])
        self.assertEqual(v("   ", "\t "), ["name", "link"])
        self.assertEqual(v(None, None), ["name", "link"])


class TestImportExport(DbTestCase):
    def write(self, data):
        p = os.path.join(self.tmp.name, "f.json")
        with open(p, "w", encoding="utf-8") as f:
            if isinstance(data, str):
                f.write(data)
            else:
                json.dump(data, f)
        return p

    def test_roundtrip(self):
        self.db.add("Ñandú", "https://é.com", "descripción\ncon salto")
        self.db.add("B", "https://b.com")
        p = os.path.join(self.tmp.name, "out.json")
        self.assertEqual(self.db.export_json(p), 2)
        other = database.LinkDatabase(os.path.join(self.tmp.name, "o.db"))
        self.assertEqual(other.import_json(p), (2, 0, 0))
        self.assertEqual(other.list_all()[1]["description"], "descripción\ncon salto")
        other.close()

    def test_duplicates_skipped(self):
        self.db.add("A", "https://a.com")
        p = self.write(
            {
                "format": config.EXPORT_FORMAT_NAME,
                "links": [
                    {"name": "A2", "link": " HTTPS://A.com "},
                    {"name": "C", "link": "https://c.com"},
                    {"name": "C again", "link": "https://c.com"},
                    {"name": "", "link": "https://d.com"},
                ],
            }
        )
        self.assertEqual(self.db.import_json(p), (1, 2, 1))
        self.assertEqual(len(self.db.list_all()), 2)

    def test_bad_formats(self):
        for bad in ["not json", "[]", {"links": []}, {"format": "link-saver", "links": 3},
                    {"format": "link-saver", "links": [5]},
                    {"format": "link-saver", "links": [{"name": 1, "link": "x"}]}]:
            with self.assertRaises(database.ImportFormatError, msg=bad):
                self.db.import_json(self.write(bad))
        self.assertEqual(self.db.list_all(), [])

    def test_missing_file(self):
        with self.assertRaises(OSError):
            self.db.import_json(os.path.join(self.tmp.name, "nope.json"))


class TestTranslationsAndConfig(unittest.TestCase):
    def test_same_keys(self):
        es, en = translations.TRANSLATIONS["es"], translations.TRANSLATIONS["en"]
        self.assertEqual(set(es), set(en))

    def test_t_and_fallback(self):
        translations.set_language("en")
        self.assertEqual(translations.t("btn_save"), "Save")
        translations.set_language("xx")
        self.assertEqual(translations.t("btn_save"), "Guardar")

    def test_language_setting(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "s.json")
            config.set_language("en", p)
            self.assertEqual(config.get_language(p), "en")
            self.assertIn(config.get_language(os.path.join(d, "none.json")), ("es", "en"))

    def test_urls(self):
        self.assertTrue(config.ISSUES_URL.endswith("/issues"))


if __name__ == "__main__":
    unittest.main()
