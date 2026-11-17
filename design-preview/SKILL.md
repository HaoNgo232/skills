---
name: design-preview
description: Publish HTML designs to a link reviewers open on a phone. Checks gh auth, finds the project's existing preview repo instead of creating one, pushes each round into its own folder so old versions stay intact, and stops to ask when the repo is ambiguous. Use when the user says "gửi design cho sếp/khách xem", "xuất link review design", "deploy design preview", "share the designs".
---

# Design preview

Deliverable: one link, opened by a non-technical reviewer on a phone, showing the real responsive pages. Each review round lives in its own folder; published rounds never change.

## Steps

1. **Auth.** `gh auth status`. Not logged in: stop and ask the user to run `gh auth login`. Done when it reports an active account.
2. **Find the repo.** In order: `.design-preview.json` at the project root, `git -C site remote -v`, then `gh repo list <owner> --limit 200 --json name,url` matched against this project's name. One clear match: use it. No match: propose `<folder-name>-designs` and ask before `gh repo create --public` — Pages on a free account requires a public repo. Ambiguous: stop and ask; guess nothing.
3. **Pick the round folder.** Next free `vN` in the repo. A project whose first round sits at the repo root keeps it there and numbers the next round `v2`.
4. **Build the round** in `site/vN/`: the design HTML files, their assets at the same relative paths, and an `index.html` gallery (thumbnail, name, one-sentence description, button per design) with thumbnails in `thumbs/`. Self-contained — nothing in a round points outside its own folder.
5. **Push and record.** Commit, pull the repo first if `site/` is already a clone, push. Update the repo-root `index.html` to list rounds newest-first, and rewrite the repo `README.md` as the durable index of every round — newest first, one row each: round folder, what it contains, the live link. Rewrite `.design-preview.json` with owner, repo, url, folder. The README is how the user finds a link months later without the session it came from.
6. **Verify.** Poll the round URL until it returns 200 (a fresh 404 for ~2 minutes is normal), then check every page and a couple of assets. Report the round link, the repo, and point the user at the README index.

## Reference

- **Private designs:** Pages needs a public repo and serves a public page regardless; password protection means Netlify or Cloudflare Pages instead.
- **Old links:** published rounds are read-only. Fixes and revisions ship as the next round folder — never edit, move or delete a round someone already received.
- **Screenshots:** Chrome's `--screenshot` cannot capture past the viewport; full-page or mobile thumbnails need CDP (`Emulation.setDeviceMetricsOverride` + `captureBeyondViewport`), or crop an existing `exports/*.png`.
