"""Collect the city's heritage building and the assessment observations for its verified parcel."""
from datetime import datetime, timezone
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

API = "https://opendata.vancouver.ca/api/explore/v2.1/catalog/datasets/"
ROOT = Path(__file__).resolve().parents[1]
EDITIONS = ["property-tax-report-" + period for period in ("2006-2010", "2011-2015", "2016-2019")] + ["property-tax-report"]
PID = "014-570-505"
FOLIO = "670170070000"


def url(dataset, where):
    return API + dataset + "/records?" + urlencode({"where": where, "limit": 100})


def fetch(dataset, where):
    with urlopen(url(dataset, where), timeout=90) as response:
        payload = json.load(response)
    if not payload["results"] or len(payload["results"]) != payload["total_count"]:
        raise ValueError("Missing or truncated source " + dataset)
    return payload["results"]


def collect(get=fetch):
    heritage, = get("heritage-sites", "id='1697'")
    if (heritage["id"], heritage["buildingnamespecifics"], heritage["streetnumber"], heritage["streetname"]) != ("1697", "Vancouver City Hall", "453", "W 12TH AV"):
        raise ValueError("Recheck heritage building and address")
    years = {}
    for dataset in EDITIONS:
        for row in get(dataset, f"pid='{PID}'"):
            if (row["pid"], row["folio"], row["to_civic_number"], row["street_name"], row["legal_type"]) != (PID, FOLIO, "453", "12TH AVE W", "LAND"):
                raise ValueError("Recheck parcel, folio, civic address and type")
            year = row["tax_assessment_year"]
            if not year:  # The city can publish a report row with no assessment.
                continue
            if year in years or len(str(year)) != 4:
                raise ValueError("Ambiguous assessment year " + str(year))
            for field in ("current_land_value", "current_improvement_value"):
                if row[field] is not None and (not isinstance(row[field], int) or row[field] < 0):
                    raise ValueError("Unexpected assessment amount")
            years[year] = {"year": year, "report": row.get("report_year"), "built": row.get("year_built"), "land": row["current_land_value"], "improvements": row["current_improvement_value"], "source": url(dataset, f"pid='{PID}' and tax_assessment_year='{year}'")}
    if len(years) < 2 or years.get("2025", {}).get("built") != "1936":
        raise ValueError("Missing confirmed City Hall evidence")
    return {"checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "pid": PID, "folio": FOLIO,
            "heritage": {key: heritage[key] for key in ("id","buildingnamespecifics","streetname","streetnumber","evaluationgroup","status","municipaldesignationm","dateoflastupdate")},
            "heritage_url": url("heritage-sites","id='1697'"), "years": [years[y] for y in sorted(years)]}


if __name__ == "__main__":
    path = ROOT / "web/data/city-hall.json"
    result = collect()
    if path.exists() and not {r["year"] for r in json.loads(path.read_text())["years"]} <= {r["year"] for r in result["years"]}:
        raise ValueError("Previously published assessment disappeared; review before replacing")
    path.write_text(json.dumps(result, indent=2) + "\n")
    print("Verified", len(result["years"]), "parcel assessment years")
