# Contributing to ZTIV

Start with a question you can answer from a synthetic trace. For example, which proposed actions actually changed the mock outbox?

## Pick one task

Browse [starter tasks](https://github.com/MRamiko/ZTIV/labels/good%20first%20issue) or [help wanted](https://github.com/MRamiko/ZTIV/labels/help%20wanted). Check for an assignee, recent comments and linked PRs. Comment with your approach and wait for confirmation before substantial work. If you need to step away, leave a short update so someone else can continue.

Discuss new dependencies, policy semantics, scoring and changes to the [roadmap](docs/ROADMAP.md) first. The maintainer reviews scope and makes final merge and release decisions.

## Run locally

Fork the repository, clone your fork and create a branch from current main. From the repository root with Python 3.11 or newer, run:

```sh
git switch -c fix/short-description
python -m ztiv.server
```

Open http://127.0.0.1:8765 and compare the same workflow with and without injected input. Stop with Ctrl+C. Scripted runs need no model, keys or Python packages. Keep the server on loopback. See the [dashboard guide](DASHBOARD.md).

## Verify your change

For Python changes, run:

```sh
python -m unittest discover -s tests -v
python -m ztiv.evaluate
git diff -- results/workflow_comparison.json
```

Investigate any differences before committing. Preserve published results and the conference archive. Use synthetic fixtures only. See the [security model](docs/SECURITY.md).

For dashboard changes, use Node.js and run:

```sh
node --check web/app.js
node tests/test_dashboard.cjs
```

Keep web/style.css and web/styles.css identical. Check keyboard navigation and a narrow viewport for UI changes. For docs, check links and try any commands you changed.

## Open a pull request

Push your branch to your fork and target MRamiko/ZTIV main. Link the issue, explain the observed behavior and include actual check results and any skipped checks. Add a regression test for a fix. Keep unrelated formatting out of the diff.

AI assistance is welcome. Describe what it helped with and what you verified yourself. Be ready to explain every change. Only contribute material you have rights to share under the [MIT license](LICENSE).

Review ideas respectfully, give specific feedback and avoid harassment or sharing private information. Use the [private reporting instructions](SECURITY.md) for suspected vulnerabilities.
