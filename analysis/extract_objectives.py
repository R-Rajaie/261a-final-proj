"""Build one row per ranked game with the early-game state at 15:00.

Reads the raw Match-V5 match and timeline JSON downloaded by lol-scraper and
writes a CSV with, for each game, blue-minus-red gold at 15:00, the dragons,
Voidgrubs, Rift Heralds and kills each side took before 15:00, who took the
first tower (and whether it fell before 15:00), plus match details used for
cleaning (queue, patch, length, remake flag, rank group).

Usage:
    python extract_objectives.py <raw_dir> <out.csv> [start] [stop]
where <raw_dir> holds matches/, timelines/ and rank_meta/puuid_buckets.json.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

CUTOFF_MS = 15 * 60 * 1000  # 15:00 in milliseconds

FIELDS = [
    "matchId", "platformId", "queueId", "gameVersion", "gameCreation",
    "gameDuration", "earlySurrender", "rankBucket", "bucketConflict",
    "blueWin", "hasFrame15", "gold15", "xp15", "kills15", "dragons15",
    "grubs15", "heralds15", "firstTowerTeam", "firstTowerMs", "tower15",
]


def sign(team_id):
    """+1 for blue (100), -1 for red (200), 0 otherwise."""
    return 1 if team_id == 100 else -1 if team_id == 200 else 0


def game_row(match, timeline, buckets):
    info = match["info"]
    parts = info["participants"]

    # rank group: most common group among the sampled players in this game
    seeded = [buckets[p["puuid"]] for p in parts if p.get("puuid") in buckets]
    bucket = Counter(seeded).most_common(1)[0][0] if seeded else ""

    blue_win = next((t["win"] for t in info["teams"] if t["teamId"] == 100), None)
    row = {
        "matchId": match["metadata"]["matchId"],
        "platformId": info.get("platformId", ""),
        "queueId": info.get("queueId", ""),
        "gameVersion": info.get("gameVersion", ""),
        "gameCreation": info.get("gameCreation", ""),
        "gameDuration": info.get("gameDuration", ""),
        "earlySurrender": any(p.get("gameEndedInEarlySurrender") for p in parts),
        "rankBucket": bucket,
        "bucketConflict": len(set(seeded)) > 1,
        "blueWin": int(bool(blue_win)) if blue_win is not None else "",
    }

    frames = timeline["info"]["frames"]
    # frame 15 is the snapshot taken at 15:00
    has15 = len(frames) > 15 and frames[15]["timestamp"] >= CUTOFF_MS - 2000
    row["hasFrame15"] = int(has15)
    if has15:
        pf = frames[15]["participantFrames"]
        gold = xp = 0
        for pid, f in pf.items():
            s = 1 if int(pid) <= 5 else -1
            gold += s * f["totalGold"]
            xp += s * f["xp"]
        row["gold15"], row["xp15"] = gold, xp

    kills = dragons = grubs = heralds = 0
    first_tower_team, first_tower_ms = 0, ""
    for fr in frames:
        for e in fr["events"]:
            t, ts = e["type"], e["timestamp"]
            if t == "BUILDING_KILL" and e.get("buildingType") == "TOWER_BUILDING" \
                    and first_tower_team == 0:
                # teamId is the team that LOST the tower
                first_tower_team = -sign(e.get("teamId"))
                first_tower_ms = ts
            if ts > CUTOFF_MS:
                continue
            if t == "CHAMPION_KILL":
                k = e.get("killerId", 0)
                if 1 <= k <= 10:
                    kills += 1 if k <= 5 else -1
                else:  # executed by a tower or monster: credit the victim's enemy
                    v = e.get("victimId", 0)
                    if 1 <= v <= 10:
                        kills += -1 if v <= 5 else 1
            elif t == "ELITE_MONSTER_KILL":
                s = sign(e.get("killerTeamId"))
                m = e.get("monsterType")
                if m == "DRAGON":
                    dragons += s
                elif m == "HORDE":
                    grubs += s
                elif m == "RIFTHERALD":
                    heralds += s
    row.update({
        "kills15": kills, "dragons15": dragons, "grubs15": grubs, "heralds15": heralds,
        "firstTowerTeam": first_tower_team, "firstTowerMs": first_tower_ms,
        "tower15": first_tower_team if first_tower_ms != "" and first_tower_ms <= CUTOFF_MS else 0,
    })
    return row


def main():
    raw = Path(sys.argv[1])
    out = Path(sys.argv[2])
    ids = sorted(p.name for p in (raw / "matches").iterdir())
    if len(sys.argv) > 4:
        ids = ids[int(sys.argv[3]):int(sys.argv[4])]
    buckets = json.loads((raw / "rank_meta" / "puuid_buckets.json").read_text())
    skipped = 0
    with out.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for name in ids:
            try:
                match = json.loads((raw / "matches" / name).read_text(encoding="utf-8"))
                tl = json.loads((raw / "timelines" / name).read_text(encoding="utf-8"))
                w.writerow(game_row(match, tl, buckets))
            except Exception as exc:  # missing timeline or broken file
                skipped += 1
                print(f"skip {name}: {type(exc).__name__}: {exc}", file=sys.stderr)
    print(f"{out}: {len(ids) - skipped} rows, {skipped} skipped")


if __name__ == "__main__":
    main()
