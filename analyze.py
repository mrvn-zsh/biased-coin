# Reads the games and compares the players to the Kelly strategy :)
#
# Two sources are possible (not more haha vv):
#   - data/flips.csv : the "flips" tab of the Google Sheet (File > Download > CSV),
#                      filled by the website (docs/index.html)
#   - data/<name>.csv : one file per game, made by game.py in the terminal
#
# Usage: python analyze.py            (all games)
#        python analyze.py first    (only the first game of each phone)

import os
import sys
import csv
from kelly import kelly_f

START = 25
BUST = 1   # less than 1 left = bust


def read_row(row):
    return {
        "money_before": float(row["money_before"]),
        "bet": float(row["bet"]),
        "side": row["side"],
        "result": row["result"],
        "money_after": float(row["money_after"]),
    }


def load_sheet(path):
    games = {}
    with open(path, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            gid = row["game_id"]
            if gid not in games:
                games[gid] = {
                    "player": row["player"],
                    "field": row["field"],
                    "attempt": int(row["attempt"]),
                    "rows": [],
                }
            games[gid]["rows"].append((int(row["flip"]), read_row(row)))
    # sort the flips of each game (the order in the sheet should already be right, just in case)
    for gid in games:
        games[gid]["rows"].sort(key=lambda x: x[0])
        games[gid]["rows"] = [r for (n, r) in games[gid]["rows"]]
    return games


def load_files(folder):
    games = {}
    for fname in sorted(os.listdir(folder)):
        if not fname.endswith(".csv") or fname == "flips.csv":
            continue
        rows = []
        with open(os.path.join(folder, fname), newline="") as file:
            for row in csv.DictReader(file):
                rows.append(read_row(row))
        games[fname[:-4]] = {"player": fname[:-4], "field": "?", "attempt": 1, "rows": rows}
    return games


def load_games(folder="data"):
    if not os.path.isdir(folder):
        return {}
    if os.path.exists(os.path.join(folder, "flips.csv")):
        return load_sheet(os.path.join(folder, "flips.csv"))
    return load_files(folder)


def analyze(rows):
    fractions = []
    on_tails = 0
    after_loss = []
    after_win = []
    for i in range(len(rows)):
        r = rows[i]
        if r["money_before"] > 0:
            frac = r["bet"] / r["money_before"]
            fractions.append(frac)
            # what did the player do just after a win / a loss?
            if i > 0:
                previous = rows[i - 1]
                if previous["side"] == previous["result"]:
                    after_win.append(frac)
                else:
                    after_loss.append(frac)
        if r["side"] == "t":
            on_tails += 1

    final = rows[-1]["money_after"] if rows else START
    return {
        "flips": len(rows),
        "final": final,
        "bust": final < BUST,
        "avg_frac": sum(fractions) / len(fractions) if fractions else 0,
        "tails": on_tails / len(rows) if rows else 0,
        "after_win": sum(after_win) / len(after_win) if after_win else None,
        "after_loss": sum(after_loss) / len(after_loss) if after_loss else None,
    }


def fmt(x):
    if x is None:
        return "  -  "
    return f"{x * 100:4.0f}%"


def summary(stats, title):
    n = len(stats)
    if n == 0:
        return
    nb_bust = sum(1 for s in stats if s["bust"])
    nb_loss = sum(1 for s in stats if s["final"] < START)
    avg = sum(s["final"] for s in stats) / n
    mean_frac = sum(s["avg_frac"] for s in stats) / n
    print(f"{title:22} n={n:3}   bust: {nb_bust / n * 100:3.0f}%   below {START}: {nb_loss / n * 100:3.0f}%   "
          f"avg final: {avg:6.2f}   avg bet: {mean_frac * 100:3.0f}%")


def main():
    games = load_games()
    if len(games) == 0:
        print("No games found. Put the flips tab of the Google Sheet in data/flips.csv,")
        print("or play in the terminal with: python game.py")
        return

    if "--first" in sys.argv:
        games = {g: games[g] for g in games if games[g]["attempt"] == 1}
        print("Only the first game of each phone.")

    f_star = kelly_f()
    print(f"Kelly strategy: always bet {f_star * 100:.0f}% of your money on heads.")
    print()
    print(f"{'player':14} {'field':14} {'flips':>5} {'final':>8} {'mean bet':>9} {'on tails':>9} {'after win':>10} {'after loss':>11}")
    all_st = []
    by_field = {}
    for gid in games:
        g = games[gid]
        s = analyze(g["rows"])
        all_st.append(s)
        by_field.setdefault(g["field"], []).append(s)
        bust = "  BUST" if s["bust"] else ""
        print(f"{g['player'][:14]:14} {g['field'][:14]:14} {s['flips']:5} {s['final']:8.2f} {fmt(s['avg_frac']):>9} "
              f"{fmt(s['tails']):>9} {fmt(s['after_win']):>10} {fmt(s['after_loss']):>11}{bust}")

    print()
    summary(all_st, "ALL PLAYERS")
    for field in sorted(by_field):
        summary(by_field[field], field)

    too_much = sum(1 for s in all_st if s["avg_frac"] > 2 * f_star)
    print()
    print(f"{too_much} players bet on average more than twice the Kelly fraction ({2 * f_star * 100:.0f}%).")
    # do people bet more after a loss than after a win?
    both = [s for s in all_st if s["after_win"] is not None and s["after_loss"] is not None]
    if both:
        # 1 point of margin: bets are rounded to the cent, so a constant fraction is never exactly constant
        n_more = sum(1 for s in both if s["after_loss"] > s["after_win"] + 0.01)
        print(f"{n_more} of {len(both)} players bet a bigger fraction after a loss than after a win.")


if __name__ == "__main__":
    main()
