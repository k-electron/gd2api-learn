# The site

The web page that shows the architecture diagrams and the results of the shop test. GitHub Pages serves the `docs`
folder of `main`; `docs/index.html` leads here, and whatever is pushed appears within a few minutes. Plain files with
relative links, so any other static host will do too.

- `index.html`: the diagrams. Shows the interactive `<name>.html` files beside it (1.2 MB each); the first command
  under *Regenerating the diagrams* in [the guide](../architecture.md) makes them.
- `results.html`: the results, in plain words and with charts. Reads `results.json` beside it, a copy of a run's
  `report.json`, and says so when there is none. Every sentence that states a result is computed from that file. Data
  from a mock run gets a large MOCK banner. The page can be replaced at any time, also while a run rewrites the data.
- `example.json` (optional, written once): one order of the live run with its request and answer, and the rule by which
  it was chosen. Its list of past orders is shortened, and says so. The page shows it only beside the run it names;
  otherwise it takes an order from `results.json`.
- `findings.json` (optional): `{"href": "findings.html", "summary": "One sentence."}` adds a link to the written
  discussion near the top of the results. A key `findings` in `results.json` with the same content does too.

The charts use [Apache ECharts](https://echarts.apache.org/) 6.1.0 (Apache License 2.0), the only third-party script. It
comes from cdn.jsdelivr.net, and the browser refuses a copy that does not match the checksum in the page, so a new version
needs a new checksum. Without it the charts are missing, but every sentence and table is still there. The font comes from
Google Fonts.

While a run is unfinished, the page shows how many requests are answered, calls every verdict provisional, and looks for
a new `results.json` every 2 minutes without moving the reader. **Only a finished run counts.** This keeps the
file current, and stops when the run is finished; publishing it is a separate step:

```bash
gd2 shop watch --run-dir runs/<folder> --every 15m --to docs/site
```
