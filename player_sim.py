# Simulated human players for the biased coin game.

# Each virtual player has a few biases that are often seen in this kind of game:
#   - his usual bet is a random fraction of his money (between 3% and 25%)
#   - after a loss he bets more to win it back (chasing losses)
#   - after a few heads in a row he thinks tails is "due" (gambler's fallacy),
#     and sometimes he bets tails for no reason
#   - sometimes he goes all in
#   - when he is close to the max (250) he can stop
# The numbers are chosen so that the bots look like the players of Haghani & Dewey (2016):
# about 28% bust, about 1/3 end below 25, about 2/3 bet on tails at least once.
# Same rules as the website: start 25, P(heads) = 0.6, max 250, 100 flips.

import os
import csv
import random
from kelly import kelly_f

START = 25
CAP = 250
P_HEADS = 0.6
MAX_FLIPS = 100
NB_PLAYERS = 137

random.seed(7)


def new_player():
    pl = {
        "base": random.uniform(0.03, 0.25),    # usual fraction he bets
        "chase": random.uniform(1.0, 1.4),     # how much he raises his bet after a loss
        "fallacy": random.uniform(0.0, 0.3),   # chance to bet tails after 3 heads in a row
        "tails": random.uniform(0.0, 0.04),    # chance to bet tails on any flip
        "all_in": random.uniform(0.0, 0.02),   # chance to bet everything on a flip
    }
    # 1 player in 4 never bets on tails
    if random.random() < 0.25:
        pl["fallacy"] = 0
        pl["tails"] = 0
    return pl


def play_human(pl):
    money = START
    frac = pl["base"]
    heads_row = 0
    rows = []
    for flip in range(1, MAX_FLIPS + 1):
        if money < 0.01 or money >= CAP:
            break
        # stop early when the gain is good enough
        if money > 0.8 * CAP and random.random() < 0.3:
            break

        side = "h"
        if heads_row >= 3 and random.random() < pl["fallacy"]:
            side = "t"
        elif random.random() < pl["tails"]:
            side = "t"

        f = frac
        if random.random() < pl["all_in"]:
            f = 1
        bet = round(min(money, f * money), 2)
        if bet <= 0:
            break

        result = "h" if random.random() < P_HEADS else "t"
        before = money
        if result == side:
            money = min(money + bet, CAP)
            frac = pl["base"]                         # back to his usual bet
        else:
            money = money - bet
            frac = min(1, frac * pl["chase"])         # bet more to win it back
        money = round(money, 2)

        if result == "h":
            heads_row += 1
        else:
            heads_row = 0
        rows.append([flip, round(before, 2), bet, side, result, money])
    return rows


def play_kelly():
    money = START
    f = kelly_f(P_HEADS)
    for flip in range(MAX_FLIPS):
        if money >= CAP:
            break
        bet = f * money
        if random.random() < P_HEADS:
            money = min(money + bet, CAP)
        else:
            money = money - bet
    return money


def median(values):
    values = sorted(values)
    n = len(values)
    if n % 2 == 1:
        return values[n // 2]
    return (values[n // 2 - 1] + values[n // 2]) / 2


def save_csv(games, path):
    # same columns as the "flips" tab of the Google Sheet, so analyze.py can read it
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as file:
        w = csv.writer(file)
        w.writerow(["game_id", "player", "field", "attempt", "flip",
                    "money_before", "bet", "side", "result", "money_after"])
        for i in range(len(games)):
            for r in games[i]:
                w.writerow([f"sim{i}", f"bot{i}", "Simulated", 1] + r)


def main():
    games = []
    finals = []
    for i in range(NB_PLAYERS):
        rows = play_human(new_player())
        games.append(rows)
        finals.append(rows[-1][5] if rows else START)

    bust = sum(1 for x in finals if x < 1) / NB_PLAYERS
    capped = sum(1 for x in finals if x >= CAP) / NB_PLAYERS
    below = sum(1 for x in finals if x < START) / NB_PLAYERS
    tails = sum(1 for g in games if any(r[3] == "t" for r in g)) / NB_PLAYERS
    fracs = [r[2] / r[1] for g in games for r in g if r[1] > 0]

    kelly = [play_kelly() for i in range(NB_PLAYERS)]
    k_bust = sum(1 for x in kelly if x < 1) / NB_PLAYERS
    k_capped = sum(1 for x in kelly if x >= CAP) / NB_PLAYERS

    print(f"{NB_PLAYERS} simulated players, start {START}, max {CAP}, {MAX_FLIPS} flips")
    print()
    print(f"{'':22} {'humans':>8} {'Kelly 20%':>10}")
    print(f"{'bust (< 1)':22} {bust * 100:7.1f}% {k_bust * 100:9.1f}%")
    print(f"{'reached the max':22} {capped * 100:7.1f}% {k_capped * 100:9.1f}%")
    print(f"{'median final money':22} {median(finals):8.2f} {median(kelly):10.2f}")
    print(f"{'ended below 25':22} {below * 100:7.1f}%")
    print(f"{'bet on tails once':22} {tails * 100:7.1f}%")
    print(f"{'average bet':22} {sum(fracs) / len(fracs) * 100:7.1f}% {kelly_f(P_HEADS) * 100:9.1f}%")

    save_csv(games, "data/flips.csv")
    print()
    print("Simulated games saved in data/flips.csv (same format as the Google Sheet).")


if __name__ == "__main__":
    main()
