# Checks for the math and the simulation. Run with: python tests.py

import random
from math import log
from kelly import growth, kelly_f, ruin_thresh, exp_wealth
import simulation


def test_kelly_fraction():
    assert abs(kelly_f(0.6) - 0.2) < 1e-12
    assert abs(kelly_f(0.5)) < 1e-12   # fair coin: don't bet


def test_kelly_is_the_maximum():
    f_star = kelly_f()
    # g(f*) is bigger than g at all the other fractions we try
    for i in range(1, 100):
        f = i / 100
        assert growth(f) <= growth(f_star) + 1e-12
    # the derivative is ~0 at f* (finite difference)
    h = 1e-6
    derivative = (growth(f_star + h) - growth(f_star - h)) / (2 * h)
    assert abs(derivative) < 1e-6


def test_ruin_threshold():
    f0 = ruin_thresh()
    assert abs(growth(f0)) < 1e-9
    assert 0.38 < f0 < 0.40


def test_expected_wealth_by_simulation():
    # the average of many games should be close to the formula (small f so the variance is small)
    random.seed(3)
    f = 0.1
    n = 20
    total = 0
    nb = 20000
    for i in range(nb):
        money = 25
        for k in range(n):
            if random.random() < 0.6:
                money *= 1 + f
            else:
                money *= 1 - f
        total += money
    assert abs(total / nb - exp_wealth(25, f, n)) / exp_wealth(25, f, n) < 0.02


def test_median_follows_growth_rate():
    # log(median / start) / n should be close to g(f)
    random.seed(4)
    finals = [simulation.play_frac(0.2)[-1] for i in range(4000)]
    med = simulation.median(finals)
    rate = log(med / simulation.START) / simulation.NB_FLIPS
    assert abs(rate - growth(0.2)) < 0.01


if __name__ == "__main__":
    test_kelly_fraction()
    test_kelly_is_the_maximum()
    test_ruin_threshold()
    test_expected_wealth_by_simulation()
    test_median_follows_growth_rate()
    print("All tests passed!")
