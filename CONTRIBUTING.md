# Contributing to RESQ-AI

Start with [the browser walkthrough](https://shashwatmishra18.github.io/RESQ-AI/). It uses fictional data and works without a login. The local application is a separate test. Please say which one you tried.

## Feedback

- For setup and usability notes, [reply in the first-run thread](https://github.com/shashwatmishra18/RESQ-AI/issues/18). Include your OS or browser, the version if known and what you were trying to do.
- For a reproducible defect, search existing issues before opening one. Describe the smallest steps, expected result and actual result. Use only synthetic examples. Remove personal data, secrets, local paths and private attachments.
- Report potential security problems privately to the maintainer using the contact on [the GitHub profile](https://github.com/shashwatmishra18). Keep sensitive technical details off public issues.

## Development

1. Fork the repository. Create a focused branch from the current main branch.
2. Follow the [local setup](README.md#try-the-local-demo). Keep your ordinary SQLite file separate from disposable runs.
3. Add a regression test or a reproducible documentation example. Keep the pull request focused on one problem.
4. From backend, run `python -m pytest -q` in the Python 3.12 environment. From frontend, run `npm run typecheck`, `npm run lint`, `npm test -- --reporter=dot` and `npm run build`.
5. In your PR, describe the user-visible change, what you ran and any limits. If the UI changed, include a narrow-screen check. Link a related issue if one exists.

## Project boundaries

Preserve the distinction between simulated physical exposure and model estimates. A route requires a connected graph. Keep human approval explicit. Use fixed seeds and report failures as well as successes.

The [browser walkthrough source](preview/index.html) is self-contained. Open it directly to test changes. The published copy lives on the `gh-pages` branch. Review the walkthrough separately from the full application.
