# BrzozowskiWojciech.github.io

Static GitHub Pages site (`index.html` and `privacy.html`) backing Google OAuth verification for the personal `wojomarchy backup` (`rclone` + `restic`) tool.

## Contracts
- `privacy.html` MUST explicitly document the `drive.file` scope, client-side encryption, and zero third-party sharing.
- Keep both HTML files valid HTML5 with zero external scripts, cookies, or trackers.

## Verification
- HTML validation: `tidy -q -e index.html privacy.html`
- Live endpoint check: `curl -fsSL https://brzozowskiwojciech.github.io/privacy.html | grep -q 'drive.file'`

## Workflow
- Never commit or push directly to `main`; use feature branches and open a PR.
