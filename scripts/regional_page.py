"""Render the verified parcel's history even when JavaScript is disabled."""
from html import escape
import json


def money(value):
    return "Unavailable" if value is None else f"${value:,}"


def publish_page(stage):
    data = json.loads((stage / "data/city-hall.json").read_text())
    heritage = data["heritage"]
    years = data["years"]
    rows = []
    for item in reversed(years):
        land, improvements = item["land"], item["improvements"]
        total = None if None in (land, improvements) else land + improvements
        rows.append(f'<tr><th scope="row">{escape(item["year"])}</th><td>{money(land)}</td><td>{money(improvements)}</td><td>{money(total)}</td><td><a href="{escape(item["source"],quote=True)}">City record {escape(item["year"])}</a></td></tr>')
    body = f'''<p class="meta">City records checked {escape(data["checked_at"][:10])} UTC</p>
<h2>One building, two address formats</h2><dl><dt>Heritage register</dt><dd>453 W 12TH AV · Vancouver City Hall</dd><dt>Property tax roll</dt><dd>453 12TH AVE W</dd><dt>Parcel identifier</dt><dd>{escape(data["pid"])}</dd><dt>Assessment folio</dt><dd>{escape(data["folio"])}</dd></dl>
<p>The City’s heritage building record 1697 lists evaluation group {escape(heritage["evaluationgroup"])}, status {escape(heritage["status"])} and municipal designation “{escape(heritage["municipaldesignationm"])}”. The 2025 tax record gives a build year of 1936. Other monuments and landscape entries share this address. The table follows the single LAND parcel and folio identified above.</p>
<p><a href="{escape(data["heritage_url"],quote=True)}">Read the exact heritage building record</a> · <a href="https://opendata.vancouver.ca/explore/dataset/heritage-sites/information/">City heritage dataset notes</a></p>
<h2>Compare assessment years</h2><div class="controls" id="controls" hidden><label>From assessment year<select id="from"></select></label><label>To assessment year<select id="to"></select></label></div><p id="change" role="status"></p>
<h2>Annual assessed values</h2><div class="scroll" tabindex="0" aria-label="Assessment history"><table><caption>Nominal Canadian dollars, {years[0]["year"]}–{years[-1]["year"]}</caption><thead><tr><th>Assessment year</th><th>Land</th><th>Improvements</th><th>Combined</th><th>Source</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>
<h2>Reading the parcel history</h2><p>Each assessment year uses the current land and current improvement fields from that year’s municipal record. The combined value adds the two published components. A missing component makes the combined value unavailable. These figures describe assessed values. Sale proceeds and property tax payable are separate measures.</p>
<p>A civic address can cover several parcels or strata lots. This profile includes one verified parcel and makes no building-wide estimate from other lots. Directory evidence requires a verified address and edition; no directory scan is attributed to this building here.</p><p><a href="https://opendata.vancouver.ca/explore/dataset/property-tax-report/information/">City of Vancouver property tax report and terms</a> · <a href="../data/city-hall.json">Download the cited observations</a></p>'''
    page = stage / "vancouver-city-hall/index.html"
    page.write_text(page.read_text().replace("DETAIL_CONTENT", body))
    base = "https://coolcode.ca/addresschronicle/"
    (stage / "sitemap.xml").write_text(f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{base}</loc></url><url><loc>{base}vancouver-city-hall/</loc></url></urlset>\n')
