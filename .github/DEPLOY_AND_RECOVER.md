# How the site goes live, and how to put it back

## Going live
1. A change is posted as a pull request. **Website checks → validate** must be green.
2. Dom merges it. Nothing else publishes pages.
3. GitHub Pages publishes `main` within a few minutes, at the address in the `CNAME` file.

Two automatic jobs write to their own data branches, never to `main`: `shop-data` (hourly shop list) and
`sunday-data` (Sunday song). The Saturday Passages job puts its pages on `passages-release` and opens an issue
for Dom's approval.

## Undo the last change (use this first)
1. Open the merged pull request on GitHub and press **Revert**. That makes a new pull request.
2. Wait for the green check, then merge it. The old version is back in a few minutes.

## Go back to a known good version
Save a version by making a GitHub release with a tag named `production-YYYY-MM-DD` on `main`.
To restore one, on a new branch:

    git fetch origin main --tags
    git switch -c restore-site origin/main
    git restore --source production-YYYY-MM-DD --staged --worktree .
    git restore --source origin/main --staged --worktree .github/workflows .github/scripts/test_site_quality.cjs .github/scripts/lighthouse_budget.cjs .github/DEPLOY_AND_RECOVER.md
    git commit -m "Restore the site to production-YYYY-MM-DD"
    git push -u origin restore-site

The third command keeps today's safety rules. Do not skip it: versions from before December 26, 2026 have a
Saturday job that pushes to `main` without approval.

Open the pull request and merge it once the check is green. History is kept, so this can be undone too.

## If the site is down
- **Actions → myghostheart.com is up** checks every 15 minutes and emails on failure.
- **Actions → pages build and deployment** shows whether publishing failed. **Re-run all jobs** retries it.
- **Settings → Pages** should show the custom domain with **Enforce HTTPS** on.

## If a check says pages do not match their sources
Someone edited a finished page by hand, or a dated item came due. Run
`python3 .github/scripts/build_site.py` and commit the result.
