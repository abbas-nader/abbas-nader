# GitHub Profile Traffic Analytics

This repository contains the profile README and an automated workflow that collects traffic statistics for repositories owned by `abbas-nader`.

## Files

- `README.md`: Profile page and traffic summary.
- `.github/workflows/update-traffic.yml`: Runs daily and can also be started manually.
- `scripts/update_traffic.py`: Fetches repository traffic and updates the README.
- `traffic-history.json`: Stores daily traffic snapshots so history can extend beyond GitHub's 14-day API window.

## One-time setup

1. Create a fine-grained personal access token in GitHub.
2. Select the repositories whose traffic you want to collect. You can select all repositories owned by your account.
3. Grant the token read access to repository metadata and the repository administration/traffic data required by GitHub's traffic endpoint.
4. In this profile repository, open **Settings → Secrets and variables → Actions**.
5. Create a repository secret named `PROFILE_STATS_TOKEN` and paste the token value.
6. Open **Settings → Actions → General** and allow GitHub Actions to have read and write permissions if the repository's policy requires it. The workflow declares `contents: write`.
7. Open **Actions → Update repository traffic → Run workflow** to perform the first collection.

## Important notes

- The profile view counter uses the external Komarev service.
- GitHub reports aggregate traffic; it does not reveal the identities of visitors.
- GitHub's traffic API exposes a rolling 14-day window. This workflow stores each collected day's values in `traffic-history.json`.
- Historical collection starts when this workflow is enabled. Earlier traffic cannot be reconstructed by this script.
- Daily unique visitors are not globally unique across the full period. Adding daily unique counts can count the same visitor on multiple days.
- Never put the personal access token in the README or source code. Store it only as an Actions secret.
- Repositories the token cannot access will be skipped.
