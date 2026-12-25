# The site

The web page that shows the architecture diagrams and the results of the shop test. GitHub Pages serves the `docs`
folder of `main`; `docs/index.html` leads here, and whatever is pushed appears within a few minutes. Plain files with
relative links, so any other static host will do too.

- `index.html`: the diagrams. Shows the interactive `<name>.html` files beside it (1.2 MB each); the first command
  under *Regenerating the diagrams* in [the guide](../architecture.md) makes them.
- `results.html`: the charts. Reads `results.json` beside it, a copy of a run's `report.json`, and says so when there
  is none. Every sentence is computed from that file. Data from a mock run gets a large MOCK banner.

While a run is unfinished, the page shows how many requests are answered, calls every verdict provisional, and looks for
a new `results.json` every 2 minutes without moving the reader. **Only a finished run counts.** This keeps the
file current, and stops when the run is finished; publishing it is a separate step:

```bash
gd2 shop watch --run-dir runs/<folder> --every 15m --to docs/site
```
