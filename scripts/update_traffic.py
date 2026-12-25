import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API = "https://api.github.com"
OWNER = "abbas-nader"
HISTORY_FILE = Path("traffic-history.json")
README_FILE = Path("README.md")
START_MARKER = "<!-- TRAFFIC:START -->"
END_MARKER = "<!-- TRAFFIC:END -->"


def request_json(url, token):
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "github-profile-traffic-collector",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def get_owned_repositories(token):
    repositories = []
    page = 1

    while True:
        url = f"{API}/user/repos?affiliation=owner&per_page=100&page={page}"
        batch = request_json(url, token)
        if not batch:
            break

        repositories.extend(
            repo for repo in batch
            if repo.get("owner", {}).get("login", "").lower() == OWNER.lower()
        )
        page += 1

    return repositories


def load_history():
    if not HISTORY_FILE.exists():
        return {}
    try:
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def collect_traffic(repositories, token, history):
    collected = 0

    for repo in repositories:
        name = repo["name"]
        full_name = repo["full_name"]
        url = f"{API}/repos/{urllib.parse.quote(OWNER)}/{urllib.parse.quote(name)}/traffic/views"

        try:
            result = request_json(url, token)
        except urllib.error.HTTPError as error:
            print(f"Skipping {full_name}: HTTP {error.code}")
            continue
        except (urllib.error.URLError, TimeoutError) as error:
            print(f"Skipping {full_name}: {error}")
            continue

        repo_history = history.setdefault(full_name, {})
        for item in result.get("views", []):
            day = datetime.fromisoformat(
                item["timestamp"].replace("Z", "+00:00")
            ).date().isoformat()
            repo_history[day] = {
                "views": int(item.get("count", 0)),
                "uniques": int(item.get("uniques", 0)),
            }

        collected += 1
        time.sleep(0.15)

    print(f"Collected traffic for {collected} repositories.")


def render_table(history):
    rows = []

    for full_name, days in history.items():
        tracked_views = sum(day.get("views", 0) for day in days.values())
        recent_days = sorted(days.keys())[-14:]
        recent_views = sum(days[day].get("views", 0) for day in recent_days)
        recent_uniques = sum(days[day].get("uniques", 0) for day in recent_days)
        rows.append((tracked_views, full_name, recent_views, recent_uniques))

    rows.sort(reverse=True)

    if not rows:
        return "_هنوز آماری ثبت نشده است. پس از اجرای موفق گردش‌کار، جدول اینجا نمایش داده می‌شود._"

    lines = [
        "| مخزن | بازدید ثبت‌شده از شروع ردیابی | بازدید ۱۴ روز اخیر | مجموع بازدیدکنندگان یکتای روزانه در ۱۴ روز اخیر |",
        "|---|---:|---:|---:|",
    ]

    for tracked, full_name, recent, uniques in rows:
        repo_name = full_name.split("/", 1)[1]
        link = f"https://github.com/{full_name}"
        lines.append(
            f"| [{repo_name}]({link}) | {tracked:,} | {recent:,} | {uniques:,} |"
        )

    lines.append("")
    lines.append(
        f"_آخرین به‌روزرسانی: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}_"
    )
    return "\n".join(lines)


def update_readme(table):
    readme = README_FILE.read_text(encoding="utf-8")
    start = readme.find(START_MARKER)
    end = readme.find(END_MARKER)

    if start == -1 or end == -1 or end < start:
        raise RuntimeError("Traffic markers were not found in README.md.")

    content_start = start + len(START_MARKER)
    updated = readme[:content_start] + "\n" + table + "\n" + readme[end:]
    README_FILE.write_text(updated, encoding="utf-8")


def main():
    token = os.environ.get("PROFILE_STATS_TOKEN")
    if not token:
        raise RuntimeError("Missing PROFILE_STATS_TOKEN secret.")

    history = load_history()
    repositories = get_owned_repositories(token)
    collect_traffic(repositories, token, history)

    HISTORY_FILE.write_text(
        json.dumps(history, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    update_readme(render_table(history))


if __name__ == "__main__":
    main()
