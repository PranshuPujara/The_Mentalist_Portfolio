#!/usr/bin/env python3
"""Refresh stats.json from Codeforces and LeetCode. Standard library only.

    python3 build.py && python3 scripts/fetch_stats.py   # handles come from the #cfg block in dist/index.html
    CF_HANDLE=me LC_HANDLE=me python3 scripts/fetch_stats.py

A source that cannot be reached keeps its previous figures (and its old timestamp), so one bad
run never erases good data. Exit code: 0 if at least one source was refreshed, 1 if none were.
"""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
INDEX = os.environ.get("STATS_INDEX", os.path.join(DIST, "index.html"))
OUT = os.environ.get("STATS_OUT", os.path.join(DIST, "stats.json"))
CF = os.environ.get("CF_API_BASE", "https://codeforces.com/api").rstrip("/")
LC = os.environ.get("LC_GRAPHQL", "https://leetcode.com/graphql")
UA = "Mozilla/5.0 (compatible; portfolio-stats/1.0; +https://github.com)"
HANDLE = re.compile(r"^[\w.\-]{1,40}$")

EMPTY = {
    "schema": 1,
    "codeforces": {"rating": None, "maxRating": None, "rank": None, "maxRank": None, "contests": None, "last": None, "updated": None},
    "leetcode": {"rating": None, "maxRating": None, "topPercentage": None, "contests": None, "globalRanking": None, "totalParticipants": None, "solved": None, "updated": None},
}
Q_CONTEST = ("query userContestRankingInfo($username: String!) { userContestRanking(username: $username) "
             "{ attendedContestsCount rating globalRanking totalParticipants topPercentage } }")
Q_HISTORY = ("query userContestHistory($username: String!) { userContestRankingHistory(username: $username) "
             "{ attended rating } }")
Q_SOLVED = ("query userSolved($username: String!) { matchedUser(username: $username) "
            "{ submitStatsGlobal { acSubmissionNum { difficulty count } } } }")


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def log(msg):
    print(msg, flush=True)


def request(url, data=None, headers=None, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers={"User-Agent": UA, **(headers or {})})
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, ValueError, OSError) as e:
            last = e
            time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"{url.split('?')[0]}: {last}")


def read_handles():
    h = {"codeforces": os.environ.get("CF_HANDLE"), "leetcode": os.environ.get("LC_HANDLE")}
    try:
        html = open(INDEX, encoding="utf-8").read()
        m = re.search(r'<script type="application/json" id="cfg">(.*?)</script>', html, re.S)
        cfg = json.loads(m.group(1))["handles"] if m else {}
    except (OSError, ValueError, KeyError):
        cfg = {}
    for k in h:
        h[k] = h[k] or cfg.get(k)
        if not h[k] or h[k].upper().startswith("YOUR_") or not HANDLE.match(h[k]):
            h[k] = None
    return h


def codeforces(handle):
    q = urllib.parse.quote(handle)
    info = request(f"{CF}/user.info?handles={q}")
    time.sleep(2.2)                                   # Codeforces asks for at most one call per two seconds
    hist = request(f"{CF}/user.rating?handle={q}")
    if info.get("status") != "OK" or hist.get("status") != "OK":
        raise RuntimeError("Codeforces answered FAILED: " + str(info.get("comment") or hist.get("comment")))
    u, rows = info["result"][0], hist["result"]
    if u.get("rating") is None:
        raise RuntimeError("that Codeforces handle has no rating yet")
    last = rows[-1] if rows else None
    peak = max(u["rating"], u.get("maxRating") or 0)  # the page shows the peak, so the peak must never be below the current rating
    return {
        "rating": u["rating"], "maxRating": peak, "rank": u.get("rank"), "maxRank": u.get("maxRank"),
        "contests": len(rows),
        "last": {"name": last["contestName"], "change": last["newRating"] - last["oldRating"],
                 "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(last["ratingUpdateTimeSeconds"]))} if last else None,
        "updated": now(),
    }


def leetcode(handle):
    hdr = {"Content-Type": "application/json", "Referer": f"https://leetcode.com/u/{handle}/", "Origin": "https://leetcode.com"}

    def gql(query):
        out = request(LC, json.dumps({"query": query, "variables": {"username": handle}}).encode(), hdr)
        if out.get("errors"):
            raise RuntimeError("LeetCode: " + str(out["errors"][0].get("message")))
        return out["data"]

    ranking = gql(Q_CONTEST).get("userContestRanking")
    if not ranking or ranking.get("rating") is None:
        raise RuntimeError("that LeetCode handle has no contest rating yet")
    current = round(ranking["rating"])
    peak = current
    try:                                              # the page shows the peak rating, which LeetCode only exposes through the contest history
        history = gql(Q_HISTORY).get("userContestRankingHistory") or []
        rated = [row["rating"] for row in history if row.get("attended") and row.get("rating") is not None]
        peak = max([current] + [round(r) for r in rated])
    except (RuntimeError, KeyError, TypeError) as e:
        log(f"  leetcode: contest history skipped, peak kept at the best known figure ({e})")
        peak = None
    solved = None
    try:
        user = gql(Q_SOLVED).get("matchedUser") or {}
        for row in (user.get("submitStatsGlobal") or {}).get("acSubmissionNum") or []:
            if row.get("difficulty") == "All":
                solved = row.get("count")
    except RuntimeError as e:                         # the solved count is a nice-to-have; the rating is what matters
        log(f"  leetcode: solved count skipped ({e})")
    return {
        "rating": current, "maxRating": peak, "topPercentage": ranking.get("topPercentage"), "contests": ranking.get("attendedContestsCount"),
        "globalRanking": ranking.get("globalRanking"), "totalParticipants": ranking.get("totalParticipants"), "solved": solved,
        "updated": now(),
    }


def load_previous():
    """Start from the last deployed copy (the freshest figures), failing that the file on disk, so a bad run never loses figures."""
    for loader in (lambda: request(os.environ["PREVIOUS_STATS_URL"], tries=1) if os.environ.get("PREVIOUS_STATS_URL") else None,
                   lambda: json.load(open(OUT, encoding="utf-8"))):
        try:
            data = loader()
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    return json.loads(json.dumps(EMPTY))


def main():
    handles = read_handles()
    stats = load_previous()
    stats["schema"] = 1
    for k in ("codeforces", "leetcode"):
        stats.setdefault(k, dict(EMPTY[k]))
    done = 0
    for key, fn in (("codeforces", codeforces), ("leetcode", leetcode)):
        if not handles[key]:
            log(f"{key}: no handle set, skipped")
            continue
        try:
            before = stats[key].get("maxRating")
            fresh = fn(handles[key])
            if fresh.get("maxRating") is None:        # history unavailable this run: keep the old peak (but never below the new rating)
                fresh["maxRating"] = before
            stats[key].update(fresh)
            peak = [v for v in (stats[key].get("maxRating"), before, stats[key]["rating"]) if isinstance(v, (int, float))]
            stats[key]["maxRating"] = max(peak)       # a peak can only go up
            done += 1
            log(f"{key}: ok, shown rating {stats[key]['maxRating']} (peak), current {stats[key]['rating']}")
        except Exception as e:                       # keep the previous figures for this source
            log(f"{key}: failed, keeping previous figures ({e})")
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=1)
        f.write("\n")
    os.replace(tmp, OUT)
    log(f"wrote {OUT}")
    return 0 if done else 1


if __name__ == "__main__":
    sys.exit(main())