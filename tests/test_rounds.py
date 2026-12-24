import json
import subprocess
from pathlib import Path

import pytest
import yaml

from rounds.model import compare, cut, draw, learn, play

ROOT = Path(__file__).resolve().parents[1]
C = yaml.safe_load((ROOT / "config.yml").read_text())


@pytest.fixture(scope="module")
def m():
    return learn(C)


@pytest.fixture(scope="module")
def r(m):
    return compare(C, m)


def test_every_home_is_counted_once(r):
    for v in r.values():
        assert v["ok"] + v["late"] + v["told"] + v["wrong"] == pytest.approx(1000)


def test_each_check_asks_for_about_the_same_photos(r):
    assert all(85 < r[k]["photo"] < 110 for k in ("random", "distance", "learned"))


def test_learned_score_beats_simpler_choices(r):
    assert r["learned"]["wrong"] < r["distance"]["wrong"] < r["random"]["wrong"] < r["none"]["wrong"]


def test_photo_everywhere_catches_most_but_takes_longest(r):
    assert r["all"]["wrong"] == min(v["wrong"] for v in r.values())
    assert r["all"]["minutes"] > r["learned"]["minutes"] + 5


def test_time_moves_forward(m):
    d = play(C, draw(C, 3), "all")
    assert all(a["t"] < b["t"] for a, b in zip(d, d[1:]))


def test_web_page_plays_the_same_round(m):
    js = """import{draw,play,cut}from'./web/model.js';const[c,m]=JSON.parse(process.argv[1]);
    console.log(JSON.stringify([1,2,9,40].map(s=>['none','distance','learned','all'].map(r=>play(c,draw(c,s),r,m.coef,['none','all'].includes(r)?null:cut(m,r,.1)).map(o=>[o.state,o.photo,o.t,o.dist])))))"""
    got = json.loads(subprocess.run(["node", "--input-type=module", "-e", js, json.dumps([C, m])], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    for s, rules in zip([1, 2, 9, 40], got):
        for rule, g in zip(["none", "distance", "learned", "all"], rules):
            w = play(C, draw(C, s), rule, m["coef"], None if rule in ("none", "all") else cut(m, rule, 0.1))
            for a, b in zip(g, w):
                assert a[:2] == [b["state"], b["photo"]] and a[2] == pytest.approx(b["t"], abs=1e-9) and a[3] == pytest.approx(b["dist"], abs=1e-9)
