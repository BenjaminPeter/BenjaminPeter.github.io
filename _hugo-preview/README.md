# Peter Lab Hugo preview

From the repository root, run the following with Hugo Extended installed. The preview was tested with Hugo Extended 0.147.9.

```sh
hugo server --source _hugo-preview --bind 127.0.0.1 --port 1313
```

Open <http://localhost:1313/>. The preview reads publications and news directly from the current site's `_data` directory and reuses its images and class downloads. The new sections are in `content/`. This project has its own Hugo configuration and is separate from the Jekyll build.

Update team profiles in `content/people/`. Set `profile_url` in a person's front matter to show a Website link on their Team card. Edit news in `../_data/news.yml` and software in `../_data/software.yml`.

Edit publication references in `../_data/publist.yml`. Set `highlight: 1` to include a paper in Selected Papers and wrap team members' names in `**` in the `authors` field. `data/paper_notes.yml` holds additional summaries and coverage for the preview.

Add press or commentary links under a paper's `related_reading` in that same file. Each entry takes a `title`, `source`, `type`, and `url`. The optional `attention` entry takes a `source` and `url` for a publisher or Altmetric page with more coverage.

## Add an annotated paper

1. Copy the exported website into `static/reproductions/paper-slug/`, with the site's `index.html` at the top of that folder. Keep its CSS, scripts, and data alongside it, using relative URLs so the site works under `/reproductions/paper-slug/`.
2. Add `workflow.zip` to the same folder. Include the scripts or notebooks and a README covering how to obtain the inputs, install dependencies, and rerun the workflow. Link to the archive from the companion with `./workflow.zip`.
3. Add an item to `sites` in `content/reproductions/_index.md`. The `slug` matches the folder name. The optional `label` is the short name in the Annotated Papers dropdown, and `paper_url` links to the original paper. The Markdown below the front matter is the landing page introduction.

```yaml
sites:
  - slug: paper-slug
    label: Author 2026
    title: "Paper title"
    summary: "What readers can explore in the companion."
    paper_url: https://doi.org/10.xxxx/xxxxx
```

Check the companion and its ZIP link from <http://localhost:1313/reproductions/> before publishing.
