# CI/CD

How the site is checked and published.

## Flow

1. Create a feature branch from `main`.
2. Commit. The pre-commit hook runs lint and type check.
3. Push and open a pull request into `main`. CI runs lint, type check and build. Nothing is published.
4. Merge. Deploy builds the site and publishes it to https://alexgg278.github.io.

| Event | CI (`ci.yaml`) | Deploy (`deploy.yaml`) |
|---|---|---|
| Push to a feature branch, no pull request | no | no |
| Pull request into `main` | yes | no |
| Merge or direct push to `main` | no | yes |
| Manual run on `main` | no | yes |

## Checks

| Command | What it runs | Configuration |
|---|---|---|
| `npm run lint` | `eslint .` | `eslint.config.mjs` |
| `npm run typecheck` | `tsc --noEmit` (strict) | `tsconfig.json` |
| `npm run build` | `next build`, static site in `out/` | `next.config.ts` |

## Pre-commit hook

- File: `.githooks/pre-commit`. Runs lint and type check, and stops the commit if either fails. The build is left to CI.
- Enabled by the `prepare` script in `package.json`, which sets `git config core.hooksPath .githooks` on `npm ci` or `npm install`.
- It checks the files on disk, including unstaged changes.
- Skip once with `git commit --no-verify`. The hook is a local convenience; CI is the real gate.
- If it reports `npm: not found` (for example from an editor using a version manager), make sure Node is on the PATH of that program.

## CI: `.github/workflows/ci.yaml`

- Trigger: pull requests into `main`.
- Job `checks`: checkout, Node 22 with npm cache, `npm ci`, lint, type check, build.
- Read-only permissions. A new push to the same pull request cancels the older run.

## Deploy: `.github/workflows/deploy.yaml`

- Trigger: push to `main`, or manual run (only `main` builds).
- Job `build`: checkout, Node 22, `npm ci`, build, upload `out/` as the Pages artifact. `next build` also lints and type checks by default.
- Job `deploy`: publishes the artifact to the `github-pages` environment. Only this job can write to Pages.
- Runs go one at a time; a running deployment is not cancelled.
- `NEXT_PUBLIC_SITE_URL` is set in both workflows. Change both if the domain changes.
- GitHub Pages source must be "GitHub Actions" (Settings → Pages).

## Project changes made for deployment

- `next.config.ts`: added `output: "export"`; removed `headers()`, which static export does not support (custom cache headers no longer apply).
- Pages artifact path is `out`, not `dist`.
- `eslint.config.mjs`: ignores `out/`, otherwise lint fails on generated files after a build.
- Replaced a single combined workflow with separate CI and deploy files.

## Pending

- Run both workflows on GitHub for the first time.
- Protect `main`: require a pull request, the `checks` job passing and an up-to-date branch.
- Review the `npm audit` findings.
- The `start` script (`next start`) does not work with a static export. Preview with `python3 -m http.server -d out 3000`.
