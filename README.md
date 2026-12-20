# Address Chronicle

[Search historical directories](https://coolcode.ca/addresschronicle/) for a Halifax, Montréal, Toronto, Vancouver or Winnipeg street, house number, person or business. Search runs on your device against real, page-indexed OCR, with direct links to original scans.

<!-- coolcode:guide -->
Try 156 Notre Dame in Montréal, Adam Miller in Toronto or Boyd the baker in Winnipeg. For Halifax try Barrington and for Vancouver try Granville. OCR errors, changed street numbering and selective directory coverage can hide a match. Open the original scan and confirm the printed city heading before treating an excerpt as evidence.
Trace Vancouver City Hall from heritage building 1697 to parcel 014-570-505. Compare two assessment years, with separate land and improvement figures and an official source for each year.
<!-- /coolcode:guide -->

## Current collection

- Montréal includes the 1842–43 and 1844–45 directories.
- Toronto includes Anderson’s 1868–69 directory and the 1900 Toronto City Directory.
- Winnipeg includes Henderson’s 1891 and 1899 directories.
- Vancouver: The Elite Directory (1908), a selective social/club directory; Henderson's Greater Vancouver City Directory (1922), covering the city and surrounding municipalities.
- Halifax: the 1860, 1861 and 1862 Provincial Wesleyan Almanacks, which include business directories and provincial material; Bards & Co's 1900 business directory, which includes Halifax, Dartmouth and many other cities.

This is not a complete residential history, and it does not promise a 1925 edition or every inhabitant. Multi-city and almanac matches can relate to places outside Halifax. Results repeat each source's coverage note. Editions are taken from the actual volume/title evidence: Henderson's general catalogue date 1919 does not override its volume 1922; the 1861 almanack's title takes precedence over its catalogue publication date 1860. These distinctions are recorded in `web/data/catalogue.json`.

## Using the tool

**Read neighbouring lines** shows up to three additional OCR lines on either side, from the same page. The extra lines are temporary. The saved excerpt, citation and CSV retain just the original match. If more than one edition is represented, use the edition buttons to filter the returned excerpts and their CSV. A search retains the first 200 matches. Choose **Use this edition** on the research shelf to search an individual volume from the start. **Back to results** returns from saved evidence to the current search without another download.

Choose a collection and edition, enter an address/street/person/business and select **Search directories**. By default, Halifax searches use reviewed business-directory page ranges. Enable **Include surrounding almanac and other-city pages** to search the entire indexed volume. This avoids confusing Barrington township with Barrington Street while preserving access to advertisements and wider context. The browser downloads only the selected editions, in JSON parts below 750 KB, then searches them in a Web Worker. Searches match words within up to three neighbouring OCR lines, or an exact phrase after normalizing punctuation/case. A result can cross a column boundary: the scan remains authoritative.

Results show a source edition, OCR excerpt, printed page where available and reader scan number. **Save evidence** keeps an excerpt locally. Saved entries retain their original source/date even if the collection later changes. **Export results** produces a CSV with excerpts and citations. **Copy citation** provides a plain-text source reference. Saved evidence is limited to 200 excerpts to bound browser storage; export before clearing it.

A verified example: search **520 Granville** in the 1908 Vancouver edition. The original OCR includes “520 Granville Street, Vancouver, B.C., Canada”. This is source leaf 12, reader index 11 and printed page 4: [open the original scan](https://archive.org/details/31383021405025/page/n11/mode/1up). This is a printed address occurrence, not automatically a resident entry. The collector keeps leaf number, zero-based reader index and printed page separate; blank scanned pages still count toward the reader index. This mapping was checked against Internet Archive's BookReaderJSIA page list.

## Sources, publication and dates

The source catalogue names each Internet Archive identifier, contributing library, source title/date/volume, reviewed edition year, OCR download URL, SHA-256 of the source XML, retrieval timestamp, page count and index parts. OCR is extracted from the published DjVu XML page/line/word structure. Printed labels come from the corresponding scandata when supplied. Historical source scans remain with Internet Archive.

For Montréal, Toronto and Winnipeg the collector matches each OCR leaf to the live BookReader page list. For instance, Montréal’s 1842–43 leaf 163 opens at reader index 159, printed page 156. Four early leaves are hidden in the reader. Only visible pages enter these indexes. The 1900 Toronto scan at index 142 shows printed page 165 even though the catalogue labels it 163. That volume omits automated labels and retains the checked example. [Shopfront Diary](https://coolcode.ca/shopfrontdiary/) gives side-by-side transcriptions from these six directories.

The **Browser tool · Check and publish** workflow refreshes on the **second day of each month at 08:17 UTC** and on manual dispatch. Ordinary pushes and PRs build offline. Collection validates every volume into staging before replacing the local snapshot. Download failures, oversized data or invalid page references fail collection; the previous deployed snapshot remains unchanged. Git retains previous published snapshots. The separate schedule guard protects this workflow and itself against inactivity disablement; it is not a freshness signal.

Freshness endpoint: `data/status.json`, `checked_at`, suggested tolerance 40 days. It measures a successful check/index generation, not a new historic edition. The Vancouver parcel profile has its own check date.

## Expand or customize

Edit `config/collections.json`. Add an Internet Archive book with a public `Djvu XML` file and a reviewed historical edition year, for example another city directory:

```json
{
  "id": "ACTUAL_ARCHIVE_IDENTIFIER",
  "city": "City name",
  "year": 1910,
  "title": "Actual directory title, 1910",
  "edition_evidence": "Describe the title-page or metadata evidence for this edition.",
  "scope": "Describe the actual coverage and its limits."
}
```

For a new volume add a `reviewed_scan` object as in the Montréal entries. Record the source leaf, zero-based BookReader index and visible printed page. Set `omit_catalogue_labels` if other supplied page numbers are unreliable. Older volumes use their verified OCR sequence when this object is absent. Do not use the example identifier literally. Use a real verified source; check its scanning order and rights before adding it. Collections support up to 50 volumes and reviewed years 1700–1930. Those bounds are operational starting points in `scripts/refresh.py`, not a claim that other editions are unavailable. `directory_leaf_ranges` optionally identifies reviewed business-directory sections using source leaf numbers; `range_evidence` records the review. Reader indexes are never renumbered when applying these filters. Filters and counts derive from the catalogue. `examples` in the same file supplies optional starting searches; visitors can search any text in the indexed collection. Add historical street-name variants as separate example searches with a source, rather than silently replacing modern names.

Run:

```sh
python3 scripts/refresh.py
node --test tests/*.test.mjs
python3 -m unittest discover -s tests -v
python3 scripts/build.py
```

Commit config and generated `web/data/` together, then push to `main`. Alternatively dispatch **Browser tool · Check and publish** after the config edit; it refreshes, tests, commits the validated generated data and publishes the same build. Failed refreshes do not replace good deployments. The generated data directory is managed by the collector; do not store manual notes there.

## Privacy and requirements

Queries stay in memory and are not sent to Internet Archive. Local searches only request public index files from this site. Excerpts are stored only when explicitly saved, under `coolcode:addresschronicle:evidence`. **Clear saved evidence** removes them. Opening a scan visits Internet Archive; copy/export actions stay local. No account, API key, Worker route or server installation is required.

Python 3.12+ and Node 24+ run collection/tests/build. The app has no runtime package dependencies. CI checks the browser workflow, persistence, export, safe text and mobile layout at a project subpath. Only `dist/` is deployed; do not commit it or add a CNAME. The main catalogue record is `tool.json`; homepage, sitemap and watchdog registrations remain a separate integration step, not implied by successful app publication.

### Vancouver City Hall parcel profile

[Open the parcel history](https://coolcode.ca/addresschronicle/vancouver-city-hall/). The profile pairs municipal heritage building 1697 with the separately verified single LAND parcel 014-570-505, folio 670170070000. Annual figures are current land and improvement assessments in nominal CAD. The check enforces both civic-address variants, the building identity and the tax-roll keys. Other same-address listings, strata lots and directory scans require their own evidence.

The existing monthly workflow runs `python3 scripts/city_hall.py` against the City of Vancouver’s four property tax report editions (2006–2010, 2011–2015, 2016–2019, and current) plus Heritage Sites. Each year's observation carries its exact API query. The public `data/city-hall.json` has the retrieval clock, distinct from assessment year and the heritage record's own update date. To add another building, verify both source identifiers and exact civic forms first, then add its checks and a distinct canonical result. Duplicate years, ambiguous matches and lost historical years require review before deployment.
