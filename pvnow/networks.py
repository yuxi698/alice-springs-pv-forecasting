"""A GRU with two attentions. Each attention may or may not see the weather state.

This is the network the project started from. Its idea was that the network should look at different
variables and different past hours in different weather. The two switches below turn exactly that on
and off, so the idea can be tested.
"""

from __future__ import annotations

import math

import torch
from torch import nn

from .weather import STATES

VARIABLES = 4                       # power, irradiance, temperature, humidity
LEADS = 4
CODE = 12                           # numbers in a time code
SCORE = 16                          # width of the small networks that score


class LearnedTimeCode(nn.Module):
    """Time2Vec (Kazemi et al., 2019): three sines and one linear term for each time coordinate.

    The frequencies start around one cycle per unit, so that quarter-hours of a day differ from the
    beginning.
    """

    def __init__(self, coordinates=3, terms=4):
        super().__init__()
        self.frequency = nn.Parameter(2 * math.pi * torch.randn(coordinates, terms))
        self.phase = nn.Parameter(torch.randn(coordinates, terms))

    def forward(self, time):
        angle = time[..., None] * self.frequency + self.phase
        return torch.cat([torch.sin(angle[..., :-1]), angle[..., -1:]], dim=-1).flatten(-2)


class DualAttentionGRU(nn.Module):
    """Power for four lead times from 24 hours of power and weather.

    summary: what is known at the origin and handed to the read-out. Its first three columns are the
    probabilities of the weather states; more columns may follow, for example the newest reading.
    """

    def __init__(self, state_in_feature_attention=False, state_in_temporal_attention=False,
                 summary_size=STATES, width=32):
        super().__init__()
        self.state_in_features = state_in_feature_attention
        self.state_in_time = state_in_temporal_attention
        self.time_code = LearnedTimeCode()
        seen = VARIABLES + CODE + (STATES if state_in_feature_attention else 0)
        self.feature_score = nn.Sequential(nn.Linear(seen, SCORE), nn.Tanh(),
                                           nn.Linear(SCORE, VARIABLES))
        self.gru = nn.GRU(VARIABLES + CODE, width, batch_first=True)
        self.score_step = nn.Linear(width, SCORE, bias=False)
        self.score_step_time = nn.Linear(CODE, SCORE, bias=False)
        self.score_target_time = nn.Linear(CODE, SCORE, bias=False)
        if state_in_temporal_attention:
            self.score_state = nn.Linear(STATES, SCORE, bias=False)
        self.score = nn.Linear(SCORE, 1, bias=False)
        self.readout = nn.Sequential(nn.Linear(2 * width + CODE + summary_size + LEADS, 32),
                                     nn.Tanh(), nn.Linear(32, 1))

    def forward(self, history, history_time, target_time, summary, return_attention=False):
        """history (cases, steps, 4), times (…, 3), summary (cases, k) -> power (cases, 4)."""
        cases, steps, _ = history.shape
        state = summary[:, :STATES]
        past, ahead = self.time_code(history_time), self.time_code(target_time)

        # 1. How much does each variable count at each past step?
        seen = [history, past]
        if self.state_in_features:
            seen.append(state[:, None].expand(-1, steps, -1))
        feature_weight = torch.softmax(self.feature_score(torch.cat(seen, dim=-1)), dim=-1)
        hidden, _ = self.gru(torch.cat([VARIABLES * feature_weight * history, past], dim=-1))

        # 2. How much does each past step count for each target?
        score = (self.score_step(hidden) + self.score_step_time(past))[:, None]
        score = score + self.score_target_time(ahead)[:, :, None]
        if self.state_in_time:
            score = score + self.score_state(state)[:, None, None]
        time_weight = torch.softmax(self.score(torch.tanh(score)).squeeze(-1), dim=-1)
        context = time_weight @ hidden

        # 3. Read out one number per target.
        each = lambda x: x[:, None].expand(-1, LEADS, -1)
        lead = torch.eye(LEADS, device=history.device, dtype=history.dtype).expand(cases, -1, -1)
        read = torch.cat([context, each(hidden[:, -1]), ahead, each(summary), lead], dim=-1)
        power = self.readout(read).squeeze(-1)
        return (power, feature_weight, time_weight) if return_attention else power
