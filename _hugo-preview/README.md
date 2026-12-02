# Peter Lab Hugo preview

From the repository root, run the following with Hugo Extended installed. The preview was tested with Hugo Extended 0.147.9.

```sh
hugo server --source _hugo-preview --bind 127.0.0.1 --port 1313
```

Open <http://localhost:1313/>. The preview reads publications and news directly from the current site's `_data` directory and reuses its images and class downloads. The new sections are in `content/`. This project has its own Hugo configuration and is separate from the Jekyll build.

Update team profiles in `content/people/`. Set `profile_url` in a person's front matter to show a Website link on their Team card. Edit news in `../_data/news.yml` and software in `../_data/software.yml`.

Edit publication references in `../_data/publist.yml`. Set `highlight: 1` to include a paper in Selected Papers and wrap team members' names in `**` in the `authors` field. `data/paper_notes.yml` holds additional summaries and coverage for the preview.

Add press or commentary links under a paper's `related_reading` in that same file. Each entry takes a `title`, `source`, `type`, and `url`. The optional `attention` entry takes a `source` and `url` for a publisher or Altmetric page with more coverage.

## Build the production pages

On the GitHub Pages publishing branch, generate the Hugo pages for the custom domain and copy them to the repository root. The existing Jekyll build continues to render legacy routes such as Research and Media.

```sh
output=$(mktemp -d)
hugo --source _hugo-preview --destination "$output" --baseURL https://bpeter.org/ --environment production --minify --panicOnWarning
cp -R "$output"/. .
```
