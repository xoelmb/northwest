import tempfile
import unittest
from pathlib import Path
from ingest_oai import parse_page, stage

PAGE = b'''<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><ListRecords><record><header><identifier>oai:test:1</identifier><datestamp>2020-01-01</datestamp></header><metadata><dc xmlns:d="http://purl.org/dc/elements/1.1/"><d:title>Example</d:title><d:creator>Unknown</d:creator></dc></metadata></record><resumptionToken>next</resumptionToken></ListRecords></OAI-PMH>'''
class IngestionTests(unittest.TestCase):
    def test_parse(self):
        rows, token = parse_page(PAGE, "test")
        self.assertEqual(token, "next")
        self.assertEqual(rows[0]["metadata"]["title"], ["Example"])
        self.assertEqual(rows[0]["image_rights"], "unknown")
        self.assertNotEqual(rows[0]["candidate_id"], parse_page(PAGE, "other")[0][0]["candidate_id"])
    def test_duplicates_conflicts(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d)/"a.xml", Path(d)/"b.xml"
            a.write_bytes(PAGE)
            b.write_bytes(PAGE.replace(b"Example", b"Changed"))
            self.assertEqual(len(stage([a,a], "test")[0]), 1)
            self.assertEqual(len(stage([a,b], "test")[1]), 1)
    def test_error(self):
        with self.assertRaises(ValueError):
            parse_page(b'<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><error code="badVerb"/></OAI-PMH>', "test")
if __name__ == "__main__":
    unittest.main()
