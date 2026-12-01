# Simulates a lot of virtual players with different strategies n compares what happens with the theory from kelly.py

import random
from math import exp
from kelly import P_HEADS, growth, exp_wealth, kelly_f, ruin_thresh

START = 25          # starting money, like in the original experiment
NB_FLIPS = 100
NB_PLAYERS = 5000
RUIN = 1            # we say a player is ruined if he has less than 1 left

random.seed(1)


def play_frac(f):
    money = START
    history = [money]
    for i in range(NB_FLIPS):
        bet = f * money
        if random.random() < P_HEADS:
            money = money + bet
        else:
            money = money - bet
        history.append(money)
    return history


def martingale():
    money = START
    bet = 1
    history = [money]
    for i in range(NB_FLIPS):
        bet = min(bet, money)
        if random.random() < P_HEADS:
            money = money + bet
            bet = 1
        else:
            money = money - bet
            bet = bet * 2
        history.append(money)
    return history


def median(values):
    values = sorted(values)
    n = len(values)
    if n % 2 == 1:
        return values[n // 2]
    return (values[n // 2 - 1] + values[n // 2]) / 2


def run_strat(name, play):
    finals = []
    med_curve = []
    hists = []
    for i in range(NB_PLAYERS):
        h = play()
        hists.append(h)
        finals.append(h[-1])

    # median money after each flip (for the chart)
    for t in range(NB_FLIPS + 1):
        med_curve.append(median([h[t] for h in hists]))

    ruined = 0
    for x in finals:
        if x < RUIN:
            ruined += 1

    return {
        "name": name,
        "median": median(finals),
        "mean": sum(finals) / len(finals),
        "ruin": ruined / NB_PLAYERS,
        "med_curve": med_curve,
    }


def main():
    fractions = [0.05, 0.2, 0.5, 1.0]
    results = []
    for f in fractions:
        # lambda so that run_strat can call play_frac(f) without argument
        results.append(run_strat(f"bet {int(f * 100)}%", lambda f=f: play_frac(f)))
    results.append(run_strat("martingale", martingale))

    print(f"{NB_PLAYERS} players, {NB_FLIPS} flips, start = {START}, P(heads) = {P_HEADS}")
    print()
    print(f"{'strategy':12} {'median':>10} {'mean':>12} {'ruined':>8}")
    for r in results:
        print(f"{r['name']:12} {r['median']:10.2f} {r['mean']:12.2f} {r['ruin'] * 100:7.1f}%")

    print()
    print("Theory for the fixed fractions:")
    for f in fractions:
        typical = START * exp(NB_FLIPS * growth(f)) if f < 1 else 0
        print(f"  f = {f:.2f}: typical wealth = {typical:,.2f}   "
              f"theoretical mean = {exp_wealth(START, f, NB_FLIPS):,.0f}")

    charts(results)


def charts(results):
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib is not installed, no charts")
        return

    # the growth rate g(f)
    fs = [i / 1000 for i in range(0, 700)]
    gs = [growth(f) for f in fs]
    f_star = kelly_f()
    f_zero = ruin_thresh()
    plt.figure(figsize=(7, 4.5))
    plt.plot(fs, gs, color="tab:blue")
    plt.axhline(0, color="black", linewidth=0.8)
    plt.axvline(f_star, color="tab:green", linestyle="--", label=f"Kelly f* = {f_star:.2f}")
    plt.axvline(f_zero, color="tab:red", linestyle="--", label=f"g(f) = 0 at f = {f_zero:.2f}")
    plt.xlabel("fraction of money bet each flip (f)")
    plt.ylabel("growth rate g(f) per flip")
    plt.title("Growth rate of the wealth, P(heads) = 0.6")
    plt.legend()
    plt.tight_layout()
    plt.savefig("growth_rate.png")
    plt.close()

    # median wealth over time for each strategy
    plt.figure(figsize=(7, 4.5))
    for r in results:
        plt.plot(r["med_curve"], label=r["name"])
    plt.yscale("symlog", linthresh=1)
    plt.xlabel("flip")
    plt.ylabel("median wealth (log scale)")
    plt.title(f"Median wealth of {NB_PLAYERS} players")
    plt.legend()
    plt.tight_layout()
    plt.savefig("median_wealth.png")
    plt.close()

    # ruin probability depending on f
    test_fs = [0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
    ruins = []
    for f in test_fs:
        nb = 0
        for i in range(1000):
            if play_frac(f)[-1] < RUIN:
                nb += 1
        ruins.append(nb / 1000)
    plt.figure(figsize=(7, 4.5))
    plt.plot(test_fs, ruins, marker="o", color="tab:red")
    plt.xlabel("fraction of money bet each flip (f)")
    plt.ylabel(f"probability to end with less than {RUIN}")
    plt.title(f"Ruin after {NB_FLIPS} flips (1000 players per point)")
    plt.tight_layout()
    plt.savefig("ruin.png")
    plt.close()

    print("Charts saved: growth_rate.png, median_wealth.png, ruin.png")


if __name__ == "__main__":
    main()
