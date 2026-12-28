# The game for real people, in the terminal.
# Same rules as the Haghani & Dewey experiment (2016):
#   - you start with 25
#   - the coin lands on heads 60% of the time (the player is told this)
#   - you can bet any amount on heads or tails
#   - your money can't go above 250
# Every bet is saved in data/<name>.csv so we can analyze it later with analyze.py.

import os
import csv
import random

START = 25
MAX_MONEY = 250
P_HEADS = 0.6
MAX_FLIPS = 100    # the original game was 30 minutes, here we limit the number of flips


def ask_bet(money):
    while True:
        text = input(f"Your money: {money:.2f}. How much do you bet? (0 to stop) ")
        try:
            amount = float(text.replace(",", "."))
        except ValueError:
            print("Please write a number.")
            continue
        if amount < 0 or amount > money:
            print("You can bet between 0 and", round(money, 2))
            continue
        if amount == 0:
            return 0, None
        side = input("Heads or tails? (h/t) ").strip().lower()
        if side not in ("h", "t"):
            print("Write h or t.")
            continue
        return amount, side


def main():
    print("=== The biased coin game ===")
    print(f"You start with {START}. The coin lands on HEADS 60% of the time.")
    print(f"You can bet as much as you want on each flip. Maximum money: {MAX_MONEY}.")
    print()
    name = input("Your first name (to save your game): ").strip() or "anonymous"

    os.makedirs("data", exist_ok=True)
    fname = os.path.join("data", f"{name}.csv")
    # if the name already exists we add a number
    k = 2
    while os.path.exists(fname):
        fname = os.path.join("data", f"{name}_{k}.csv")
        k += 1

    money = START
    rows = []
    for flip in range(1, MAX_FLIPS + 1):
        if money < 0.01:
            print("You have no money left. Game over.")
            break
        if money >= MAX_MONEY:
            print(f"You reached the maximum ({MAX_MONEY}). Well done!")
            break

        amount, side = ask_bet(money)
        if amount == 0:
            print("You stop the game.")
            break

        result = "h" if random.random() < P_HEADS else "t"
        before = money
        if result == side:
            money = min(money + amount, MAX_MONEY)
            print(f"  -> {'HEADS' if result == 'h' else 'TAILS'}. You win {amount:.2f}!")
        else:
            money = money - amount
            print(f"  -> {'HEADS' if result == 'h' else 'TAILS'}. You lose {amount:.2f}.")

        rows.append([flip, round(before, 2), round(amount, 2), side, result, round(money, 2)])

    with open(fname, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["flip", "money_before", "bet", "side", "result", "money_after"])
        writer.writerows(rows)

    print()
    print(f"Final money: {money:.2f} (saved in {fname})")


if __name__ == "__main__":
    main()
