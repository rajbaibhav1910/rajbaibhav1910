import json, re, requests
from bs4 import BeautifulSoup
USER = "rajbaibhav1910"
html = requests.get(f"https://github.com/users/{USER}/contributions", timeout=30).text
soup = BeautifulSoup(html, "html.parser")
tips = {t.get("for"): t.get_text(strip=True) for t in soup.find_all("tool-tip")}
days = []
for td in soup.select("td.ContributionCalendar-day"):
    d = td.get("data-date")
    if not d: continue
    m = re.match(r"(\d+) contribution", tips.get(td.get("id"), ""))
    days.append({"date": d, "level": int(td.get("data-level", 0)), "count": int(m.group(1)) if m else 0})
days.sort(key=lambda x: x["date"])
cur = best = run = 0
for x in days:
    run = run + 1 if x["count"] else 0; best = max(best, run)
for x in reversed(days):
    if x["count"]: cur += 1
    elif x is not days[-1]: break
json.dump({"user": USER, "total": sum(x["count"] for x in days), "current_streak": cur,
           "longest_streak": best, "days": days}, open("data/contributions.json", "w"))
print(len(days), "days,", sum(x["count"] for x in days), "contributions")
