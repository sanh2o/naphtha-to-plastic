# From naphtha to plastic: who still makes money?

In 2025 American high-density polyethylene landed in the EU for €927 a tonne. Ethylene, the gas it is made from, traded between EU countries at €928. What a European naphtha cracker has left after paying for its feed fell from €699 to €355 per tonne of ethylene between 2015 and 2025, after inflation, before energy and wages. American ethane shipped to Europe left only €61 more in 2025.

- `web/` the page (static, no outside scripts). Serve it with `python3 -m http.server` from that folder.
- `scripts/fetch.py` and `scripts/fetch_more.py` download the Eurostat data; `scripts/analyse.py` (needs numpy) and `scripts/export.py` rebuild every figure from `raw/` and `config/yields.json`.
- `tests/study.test.mjs` (`node --test tests/`) and `tests/recount.py`, which works the main figures out again with separate code.

Data: Eurostat trade in goods, PRODCOM, energy balances and consumer prices, fetched 22 December 2026. Yields: Neelis and others (2005), as printed by Lawrence Berkeley National Laboratory. The report in `raw/pdf/` is not redistributed. Limits are listed under "Method and limits".

Code MIT; text and derived figures CC BY 4.0.
