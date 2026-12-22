# Publishing Kirtan’s GitHub profile

The destination is the public [kirtanParsana/kirtanParsana repository](https://github.com/kirtanParsana/kirtanParsana). Its README belongs at the repository root. The team project WinterShield is a separate repository.

## Install on macOS

Sign in to GitHub as an account with write access to the profile. Use a configured Git credential manager or SSH. Never paste credentials into project files. Unzip the archive, open Terminal in the extracted folder containing README.md and run the following. The clone uses a fresh temporary directory, so the original README stays in Git history. If cloning fails, stop and check authentication.

```bash
profile_dir="$(mktemp -d)/profile"
git clone https://github.com/kirtanParsana/kirtanParsana.git "$profile_dir" &&
mkdir -p "$profile_dir/assets" "$profile_dir/.github" &&
cp README.md SETUP.md "$profile_dir/" &&
cp -R assets/. "$profile_dir/assets/" &&
cp -R .github/. "$profile_dir/.github/" &&
cd "$profile_dir" &&
python3 .github/scripts/check.py --offline &&
git add README.md SETUP.md assets .github/scripts .github/workflows &&
git diff --cached --stat
```

Check the staged filenames, including all three hidden workflow files. If the changes look correct, run in the same Terminal session:

```bash
git commit -m "Build animated engineering profile and activity dashboard"
git push origin HEAD:main
```

If branch rules require review, push the commit to a separate branch and merge a pull request. Keep branch protection enabled. The two publishing workflows require permission to push their generated files to the default branch. If policy prevents this, leave the local snapshots in place or use a reviewed update branch.

## First refresh

1. Open [Actions](https://github.com/kirtanParsana/kirtanParsana/actions). Enable workflows if prompted.
2. The initial push to main should trigger all three workflows. If any did not start, select **contributions**, **snake** or **link-check** as needed and choose **Run workflow** on main. Wait for each manual refresh to finish before starting another. The default branch and owner must match the profile repository.
3. Open the [public profile](https://github.com/kirtanParsana) in light and dark mode. Check the hero, project links, metrics, snake and expandable calendar. GitHub can cache image revisions.

The daily refreshes run at 03:17 and 03:37 UTC. Link checks run on Mondays at 06:11 UTC. Scheduled jobs may be delayed. Only the two asset workflows request contents write access. The scripts use the built-in GitHub token, Python's standard library and a pinned checkout action. No user token, external stats endpoint or additional secrets are required.

## What the numbers mean

- The initial repository count comes from the public GitHub search `user:kirtanParsana is:public fork:false` on 22 December 2026. Activity panels show a waiting message until their first run. If a later API call fails, the previously committed images remain.
- The rolling GitHub calendar reflects contributions visible to the workflow. The streak ends on the final calendar date, including an unfinished day. Best streak means the longest run inside that displayed interval. Neither measures hours or quality.
- Repository counts and stars include public, owned, non-fork repositories. Languages use up to the top 100 languages per repository by bytes. They describe repository contents, including generated code, rather than skill level.
- The line shows weekly totals, including partial end weeks. Snake waypoints follow active dates, with connecting paths crossing gaps. The 3D view scales heights by the square root of daily counts. Training graphics are illustrations.
- The optional Komarev image counts requests, including cache and bot effects. It cannot measure unique visitors. Delete its image line if unavailable or unwanted. The offline preview omits the counter.

## Maintenance

Update the availability text, skills and project links in README.md. Update the matching SVG text and its alt text when changing names, labels or titles. Keep filenames case-sensitive. The animated banner uses four timed text clips and a matching cursor. Preserve the initial static frame when editing. The graphics use native SVG animation without scripts.

Run `python3 .github/scripts/check.py --offline` after editing or omit the flag for network checks. Access restrictions are logged as warnings. Check those links manually. The team AWS demo may go offline, so keep the repository walkthrough link. Review the pinned checkout revision periodically. For rollback, inspect the Git history and revert the profile commit and any later automated artwork commits in reverse order.
