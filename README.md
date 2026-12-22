# András Schiff: a fan directory

A plain, cream-paper website — no design to speak of — collecting Sir András Schiff on video, arranged by composer, with a page on where to watch him and a self-updating list of his upcoming concerts.

- `index.html` — videos by composer. Bach follows the order of Schiff's own collections (I–XVIII); then Haydn, Mozart, Beethoven, Schubert, Schumann, Brahms, Chopin, Janáček, Bartók; then talks, interviews and films; then masterclasses and lecture-recitals, also by composer. Every entry says what its link is (free video, subscription stream, disc, concert page, review) and whether it is an official source or a private upload.
- `watch.html` — where to watch: free official channels and platforms, archive uploads, subscription services and discs.
- `concerts.html` — upcoming concerts, read from `data/concerts.json`.
- `data/concerts.json` — the concert list. Refreshed every Monday by the GitHub Action in `.github/workflows/update-concerts.yml`, which runs `scripts/update_concerts.py` against the [ECM Records artist page](https://ecmrecords.com/artists/andras-schiff/) and commits the result if it changed. Past dates are dropped. If the page cannot be read, the old list is kept and the run fails visibly.

## Publishing on GitHub Pages

1. Put these files at the root of a repository.
2. In the repository: **Settings → Pages → Build and deployment → Source: Deploy from a branch**, branch `main`, folder `/ (root)`. Save.
3. The site appears at `https://<user>.github.io/<repository>/` after a minute or two.
4. **Settings → Actions → General → Workflow permissions: Read and write permissions**, so the concert updater can commit. Then **Actions → Update upcoming concerts → Run workflow** once to confirm it works; after that it runs itself every Monday.

Everything is static: no build step, no dependencies, Python standard library only for the updater.

## Google

`sitemap.xml` and `robots.txt` carry the placeholder `https://USERNAME.github.io/REPOSITORY/`. Replace it with the site's real address (one command from the repository root):

    sed -i 's#https://USERNAME.github.io/REPOSITORY/#https://koushiyou6.github.io/SchiffDirectory/#g' sitemap.xml robots.txt

Then in [Google Search Console](https://search.google.com/search-console): add a URL-prefix property for the site address, verify it (the HTML-file method: put Google's `google….html` file at the repository root and push), and under **Sitemaps** submit `sitemap.xml`. Use **URL inspection → Request indexing** on the home page to hurry the first crawl.

## Adding entries

Each entry on `index.html` is one `<li>`: a line with date, hall and the works, then an italic `<span class="m">` with the links, separated by ` · `. Name the link's kind ("Video, upload by …", "Concert page", "Review, …") so readers know what they will get. Timestamped YouTube links use `&t=<seconds>s`.
