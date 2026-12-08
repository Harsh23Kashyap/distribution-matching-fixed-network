import json
import os
import sys

import pytest
import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import dm_core as d  # noqa: E402
import run_extension as ext  # noqa: E402


def tiny_data(n_per_class=20):
    g = torch.Generator().manual_seed(0)
    y = torch.arange(10).repeat_interleave(n_per_class)
    x = torch.randn(len(y), 1, 28, 28, generator=g)
    return x, y, x[:50], y[:50]


def test_condense_is_deterministic_per_seed():
    x, y, _, _ = tiny_data()
    a = d.condense(x, y, 1, 2, 8, seed=3)
    b = d.condense(x, y, 1, 2, 8, seed=3)
    assert torch.equal(a[1], b[1])
    assert a[3] == b[3]


def test_arms_share_initialisation_but_differ_after_condensing():
    x, y, _, _ = tiny_data()
    fresh = d.condense(x, y, 1, 3, 8, seed=5, net_mode="fresh")
    fixed = d.condense(x, y, 1, 3, 8, seed=5, net_mode="fixed")
    assert torch.equal(fresh[0], fixed[0])
    assert not torch.equal(fresh[1], fixed[1])


def test_unknown_net_mode_rejected():
    x, y, _, _ = tiny_data()
    with pytest.raises(ValueError):
        d.condense(x, y, 1, 1, 8, seed=0, net_mode="other")


def test_run_seed_refuses_overwrite(tmp_path):
    (tmp_path / "seed1.json").write_text("{}")
    with pytest.raises(FileExistsError):
        ext.run_seed(1, tiny_data(), out_dir=str(tmp_path), iterations=1, num_eval=1, epochs=0, batch_real=8)


def test_run_seed_writes_both_arms(tmp_path):
    rec = ext.run_seed(2, tiny_data(), out_dir=str(tmp_path), iterations=1, num_eval=1, epochs=0,
                       batch_real=8)
    saved = json.loads((tmp_path / "seed2.json").read_text())
    assert set(saved["arms"]) == {"fresh", "fixed"}
    assert saved["arms"]["fresh"]["acc"] == rec["arms"]["fresh"]["acc"]


def test_seal_check_reports_missing_seal(tmp_path):
    assert ext.check_seal(str(tmp_path)) == ["no seal: results/freeze.json missing"]


def test_seal_check_detects_changed_file(tmp_path):
    from prt import integrity
    (tmp_path / "f.txt").write_text("a")
    integrity.seal(str(tmp_path), ["f.txt"])
    assert ext.check_seal(str(tmp_path)) == []
    (tmp_path / "f.txt").write_text("b")
    assert ext.check_seal(str(tmp_path)) == ["changed: f.txt"]
