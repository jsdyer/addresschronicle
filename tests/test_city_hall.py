import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from city_hall import collect, EDITIONS, FOLIO, PID, ROOT


class CityHallTests(unittest.TestCase):
    def records(self, edition, where):
        if edition == "heritage-sites":
            return [json.loads((ROOT / "web/data/city-hall.json").read_text())["heritage"]]
        year = str([2006,2011,2016,2025][EDITIONS.index(edition)])
        return [{"pid":PID, "folio":FOLIO, "legal_type":"LAND", "to_civic_number":"453", "street_name":"12TH AVE W",
                 "tax_assessment_year":year, "report_year":year, "year_built":"1936", "current_land_value":0, "current_improvement_value":None}]

    def test_empty_value_is_preserved_and_source_is_exact(self):
        result = collect(self.records)
        self.assertEqual(result["years"][0]["land"], 0)
        self.assertIsNone(result["years"][0]["improvements"])
        self.assertIn("2006-2010",result["years"][0]["source"])
        self.assertIn(PID,result["years"][0]["source"])

    def test_same_address_other_building_is_rejected(self):
        def other(edition, where):
            records = self.records(edition, where)
            if edition == "heritage-sites": records[0]["id"]="2554"
            return records
        with self.assertRaisesRegex(ValueError,"heritage"): collect(other)

    def test_other_folio_is_rejected(self):
        def other(edition, where):
            records = self.records(edition, where)
            if edition in EDITIONS: records[0]["folio"]="99999"
            return records
        with self.assertRaisesRegex(ValueError,"folio"): collect(other)
