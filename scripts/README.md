# Profile artwork

The README uses original static SVG drawings in `assets/` so they render in GitHub Markdown without JavaScript, external image generators or paid services.

- `python3 scripts/render.py`: rebuild from the last verified snapshot.
- `python3 scripts/render.py --refresh`: read current public repository information and the public GitHub contributions calendar, then rebuild.
- The scheduled GitHub Actions workflow uses the built-in repository token; no personal access token or paid API is needed. It commits changes only when the output changes.
- If GitHub changes its public calendar markup, refresh aborts before replacing the existing snapshot. The last successful artwork remains visible.
- The ASCII portrait is based on the profile photo in the supplied visual reference. Edit `portrait.txt` to change it.
- Repository counts and stars are for public repositories; contribution totals are taken from the public profile calendar. The commit trail lists authored commits in selected public projects, not every GitHub contribution.
