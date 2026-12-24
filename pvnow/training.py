"""Training of the networks."""

from __future__ import annotations

import copy
from pathlib import Path

import numpy as np
import torch
from torch import nn

from .cases import LEADS, PAST, Fold
from .config import HISTORY, POWER_SCALE
from .networks import DualAttentionGRU
from .scores import headline


class Batches:
    """Cuts the inputs of any set of origins out of arrays that stay on the device."""

    def __init__(self, fold: Fold, latest: bool, device):
        summary = [fold.irradiance_state.probabilities(fold.irradiance_statistics)]
        if latest:
            newest = (fold.latest - fold.scaler.mean_[0]) / fold.scaler.scale_[0]
            summary.append(np.nan_to_num(newest)[:, None])
        put = lambda x: torch.as_tensor(np.asarray(x, dtype="float32"), device=device)
        self.scaled, self.clock = put(fold.scaled), put(fold.clock)
        self.summary, self.power = put(np.hstack(summary)), put(fold.power / POWER_SCALE)
        self.past, self.leads = (torch.as_tensor(x, device=device) for x in (PAST, LEADS))

    def __call__(self, origins):
        steps, targets = origins[:, None] + self.past, origins[:, None] + self.leads
        return (self.scaled[steps], self._time(steps, self.past), self._time(targets, self.leads),
                self.summary[origins], self.power[targets])

    def _time(self, position, offset):
        relative = (offset.float() / HISTORY).expand(position.shape)
        return torch.cat([self.clock[position], relative[..., None]], dim=-1)


@torch.no_grad()
def predict(model, batches, origins, device) -> np.ndarray:
    """Forecasts in kW, before negative values are cut off."""
    model.eval()
    parts = torch.as_tensor(origins, device=device).split(1024)
    return POWER_SCALE * torch.cat([model(*batches(part)[:4]) for part in parts]).cpu().numpy()


def fit_network(fold: Fold, seed=11, state_in_feature_attention=False,
                state_in_temporal_attention=False, latest=True, width=32, max_epochs=120,
                patience=5, device=None, folder=None, verbose=False):
    """Returns forecasts for the validation and the test year in kW, and a record.

    The defaults are the networks of the combined system: the weather state is used at the read-out
    only, together with the newest five-minute reading. The starting network of the project has both
    switches on and `latest=False`.
    """
    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    torch.manual_seed(seed)
    batches = Batches(fold, latest, device)
    model = DualAttentionGRU(state_in_feature_attention, state_in_temporal_attention,
                             batches.summary.shape[1], width).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    order = torch.Generator().manual_seed(seed)
    train = torch.as_tensor(fold.train)
    measured, daytime = fold.targets(fold.val), fold.daytime(fold.val)

    best_error, best_weights, waited, epochs = np.inf, None, 0, 0
    while epochs < max_epochs and waited < patience:
        epochs += 1
        model.train()
        for origins in train[torch.randperm(len(train), generator=order)].split(256):
            *inputs, target = batches(origins.to(device))
            optimizer.zero_grad()
            loss = (model(*inputs) - target).abs().mean()
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
        error = headline(np.maximum(predict(model, batches, fold.val, device), 0), measured, daytime)
        if verbose:
            print(f"epoch {epochs}: validation error {1000 * error:.1f} W")
        if error < best_error:
            best_error, best_weights, waited = error, copy.deepcopy(model.state_dict()), 0
        else:
            waited += 1

    model.load_state_dict(best_weights)
    if folder is not None:
        torch.save(best_weights, Path(folder) / "weights.pt")
    val, test = (np.maximum(predict(model, batches, o, device), 0) for o in (fold.val, fold.test))
    parameters = sum(p.numel() for p in model.parameters())
    return val, test, {"epochs": epochs, "validation error": float(best_error), "parameters": parameters}


def stored_network(folder, fold: Fold, origins, state_in_feature_attention=False,
                   state_in_temporal_attention=False, latest=True, width=32, device="cpu") -> np.ndarray:
    """Forecasts in kW of one stored network, at any origins of a fold."""
    batches = Batches(fold, latest, device)
    model = DualAttentionGRU(state_in_feature_attention, state_in_temporal_attention,
                             batches.summary.shape[1], width).to(device)
    weights = torch.load(Path(folder) / "weights.pt", map_location=device, weights_only=True)
    model.load_state_dict(weights)
    return np.maximum(predict(model, batches, origins, device), 0)
