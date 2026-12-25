import copy

import numpy as np
import pytest
import torch

from pvnow.networks import DualAttentionGRU
from pvnow.scores import headline

torch.set_num_threads(2)


def inputs(cases=5, summary=3):
    generator = torch.Generator().manual_seed(0)
    draw = lambda *shape: torch.randn(*shape, generator=generator)
    state = torch.softmax(draw(cases, 3), dim=1)
    rest = draw(cases, summary - 3)
    return draw(cases, 96, 4), draw(cases, 96, 3), draw(cases, 4, 3), torch.cat([state, rest], dim=1)


@pytest.mark.parametrize("in_features, in_time", [(False, False), (True, False), (False, True), (True, True)])
def test_the_switches_do_what_they_say(in_features, in_time):
    torch.manual_seed(1)
    model = DualAttentionGRU(in_features, in_time)
    history, past, ahead, summary = inputs()
    power, by_feature, by_time = model(history, past, ahead, summary, return_attention=True)
    other = model(history, past, ahead, summary.flip(1), return_attention=True)     # other weather
    assert power.shape == (5, 4) and by_feature.shape == (5, 96, 4) and by_time.shape == (5, 4, 96)
    assert torch.allclose(by_feature.sum(-1), torch.ones(5, 96)) and torch.allclose(by_time.sum(-1), torch.ones(5, 4))
    assert torch.equal(by_feature, other[1]) == (not in_features)
    if not in_features:                     # otherwise the time weights change through the GRU
        assert torch.equal(by_time, other[2]) == (not in_time)
    assert not torch.equal(power, other[0])                                         # the read-out sees it


def test_starting_network_has_the_published_size():
    assert sum(p.numel() for p in DualAttentionGRU(True, True).parameters()) == 8_893
    assert sum(p.numel() for p in DualAttentionGRU(True, True, width=64).parameters()) == 22_397


def every_eighth_case(fold):
    small = copy.copy(fold)
    small.train, small.val, small.test = fold.train[::8], fold.val[::8], fold.test[::8]
    return small


def test_a_network_learns_something(fold, tmp_path):
    from pvnow.training import fit_network
    fold = every_eighth_case(fold)
    val, test, record = fit_network(fold, max_epochs=1, device="cpu", folder=tmp_path)
    measured, daytime = fold.targets(fold.test), fold.daytime(fold.test)
    persistence = np.repeat(fold.power[fold.test, None], 4, axis=1)
    assert test.shape == measured.shape and (test >= 0).all() and record["epochs"] == 1
    assert headline(test, measured, daytime) < headline(np.full_like(test, measured.mean()), measured, daytime)
    assert headline(test, measured, daytime) < 1.2 * headline(persistence, measured, daytime)
    assert (tmp_path / "weights.pt").exists()


def test_trees_learn_something(fold):
    from pvnow.trees import fit_quantile_trees, fit_trees
    fold = every_eighth_case(fold)
    measured, daytime = fold.targets(fold.test), fold.daytime(fold.test)
    val, test, record = fit_trees(fold, max_trees=100, device="cpu")
    persistence = np.repeat(fold.power[fold.test, None], 4, axis=1)
    assert record["trees"] == 100 and headline(test, measured, daytime) < headline(persistence, measured, daytime)
    _, quantiles, _ = fit_quantile_trees(fold, irradiance_hour=True, max_trees=50, device="cpu")
    assert quantiles.shape == (*measured.shape, 5) and (np.diff(quantiles, axis=2) >= 0).all()


def test_the_quantile_trees_are_fitted_for_the_levels_that_their_record_names():
    from pvnow import config, trees
    assert tuple(trees.QUANTILES) == config.QUANTILES
    assert list(config.QUANTILES) == sorted(config.QUANTILES)
    assert config.QUANTILES[2] == 0.5                       # `train` reads the third level as the median
