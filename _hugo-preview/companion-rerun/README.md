# November 2026 annotated-paper rerun

The four fresh readers are in `static/reproductions/<original-slug>-rerun/`. Each uses the corresponding original directory for the paper and analysis assets. The original reader routes remain available.

From the repository root, serve the Hugo preview and open one of the following routes.

- `/reproductions/peter2010-rerun/`
- `/reproductions/fstats-peter2016-rerun/`
- `/reproductions/peter2019-rerun/`
- `/reproductions/iasi2021-rerun/`

To regenerate the HTML, install Hugo Extended, Node.js, Python 3, and Pillow. Render the preview first so the generator can use the current site header.

```sh
hugo --source _hugo-preview --destination /tmp/peter-lab-preview
PYTHONDONTWRITEBYTECODE=1 python _hugo-preview/companion-rerun/build.py /tmp/peter-lab-preview/index.html
hugo --source _hugo-preview --destination /tmp/peter-lab-preview
```

`studies.py` holds the new claim records, evidence links, and follow-up literature. `equations.py` holds the selected derivations. `read-sources.cjs` reads the local transcriptions, bibliographies, and figure inventories. The analyses and their saved outputs come from the earlier workflows. See each reader’s **How this was built** view for the source and workflow links.
