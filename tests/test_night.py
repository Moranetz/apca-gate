import os, subprocess, sys
import pytest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from apca import lc
from night import best_filter, light, page


def run(*args):
    return subprocess.run([sys.executable, os.path.join(ROOT, "night.py"), *args], capture_output=True, text=True)


def test_white_is_one_and_black_is_zero():
    assert light("#ffffff") == pytest.approx(1)
    assert light("#000000") == 0


def test_blue_carries_more_than_red_for_its_brightness():
    def per_brightness(h, share): return light(h) / share
    assert per_brightness("#0000ff", 0.0722) > 50 * per_brightness("#ff0000", 0.2126)


def test_bright_red_can_beat_dim_grey():
    assert light("#ff0000") < light("#808080")      # same rough brightness: red wins
    assert light("#ff8080") > light("#202020")      # hue alone decides nothing


@pytest.mark.parametrize("require", [45, 60, 75])
def test_result_stays_readable_and_never_adds_light(require):
    for t, b in (("#000000", "#ffffff"), ("#ede6d6", "#0e2c21")):
        p, _, t2, b2 = best_filter(t, b, require)
        assert abs(lc(t2, b2)) >= require
        assert p <= page(t, b) + 1e-12


def test_asking_for_less_contrast_never_cuts_less():
    cuts = [best_filter("#000000", "#ffffff", r)[0] for r in (75, 60, 45)]
    assert cuts == sorted(cuts, reverse=True)


def test_unreadable_pair_and_bad_input_exit_differently():
    assert run("#847A6E", "#2C2F6E").returncode == 1
    assert run("nope", "#000000").returncode == 2
    assert run("#fff", "#000", "--ink", "3").returncode == 2
    for level in ("0", "nan", "500"):
        assert run("#fff", "#000", "--require", level).returncode == 2


def test_readme_example_is_current():
    readme = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    assert run("#000000", "#ffffff").stdout.strip() in readme


def test_readme_weighit_numbers():
    pairs = [("#847A6E", "#1A120E", 32), ("#847A6E", "#2B2F6E", 26), ("#B5AA9D", "#2B2F6E", 50), ("#C9BEB2", "#2B2F6E", 61)]
    assert [round(abs(lc(t, b))) for t, b, _ in pairs] == [n for *_, n in pairs]
