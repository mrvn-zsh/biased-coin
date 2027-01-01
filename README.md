# The biased coin game

A coin lands on heads 60% of the time. You start with 25 dollars. How much should you bet on each flip?

Play it here: https://mrvn-zsh.github.io/biased-coin/

Personal project, I'm in first year of a Maths & CS double degree at Université Gustave Eiffel.

## The idea

In a 2016 experiment ([Haghani & Dewey](https://papers.ssrn.com/abstract=2856963)), 61 people played this game and about 30% of them went bust, even with the odds in their favor. I wanted to find the best bet and see why people get it wrong.

## What I did

If you bet a fraction f of your money each flip, after n flips your money is about start * exp(n * g(f)), with

```
g(f) = p * ln(1 + f) + (1 - p) * ln(1 - f)
```

Here p = 0.6, so the best fraction is f = 2p - 1 = 20% (the Kelly criterion). Above about 39%, g(f) is negative and you lose almost surely.

- `kelly.py` has the formulas above, and the 39% found by bisection.
- `simulation.py` runs 5000 virtual players per strategy, 100 flips each.
- `player_sim.py` simulates 137 bots with human biases (betting more after a loss, thinking tails has to come, going all in). This is a model, not real players.
- `docs/` is the game as a website, and `game.py` is the same game in the terminal.

## Results

| Strategy | Median final money | Went bust |
|---|---|---|
| Bet 5% | 60 | 0% |
| Bet 20% (Kelly) | 187 | 0.6% |
| Bet 50% | 0.84 | 53% |
| Bet everything | 0 | 100% |
| Simulated humans (game capped at 250) | 153 | 23% |

![median wealth](median_wealth.png)

Betting everything has the biggest expected gain, but almost everyone loses. And the bots bet less than Kelly on average (16%) and still go bust, because their bets change too much.

## What I learned

- The expected value is not what a normal player gets, the median can be very different.
- How to check a formula with a simulation.
- How to put a project online with GitHub Pages.

## Run it

```
pip install matplotlib
python test.py
python simulation.py
python player_sim.py
```
