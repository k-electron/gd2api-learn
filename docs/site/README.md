# The private page

Source of the web page that shows the architecture diagrams and the live results. It is published by hand
as a private page; GitHub does not serve it.

- `index.html`: the diagrams. Needs the interactive `<name>.html` files beside it, which are not in git (1.2 MB
  each); the first command under *Regenerating the diagrams* in [the guide](../architecture.md) makes them.
- `results.html`: the charts. Reads `results.json` beside it, a copy of the run's `report.json`. Every sentence is
  computed from that file. Data from a mock run gets a large MOCK banner.
