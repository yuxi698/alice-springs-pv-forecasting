"""The weather state: three kinds of last hour, found without labels.

The same class is used twice. With irradiance it feeds the networks. With the array's own power it
sets the width of the prediction intervals without reading the irradiance sensor.
"""

from __future__ import annotations

import numpy as np
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler

STATES = 3
LOW_SUN = 3                         # label of the hours that are too dark to be classified


class WeatherState:
    """Gaussian mixture on the four last-hour statistics of the training years."""

    def __init__(self, statistics: np.ndarray, minimum: float):
        self.minimum = minimum
        rows = statistics[self._usable(statistics)]
        self.scaler = StandardScaler().fit(rows)
        self.mixture = GaussianMixture(STATES, reg_covar=1e-5, n_init=5, random_state=11)
        self.mixture.fit(self.scaler.transform(rows))

    def _usable(self, statistics):
        return np.isfinite(statistics).all(axis=1) & (np.nan_to_num(statistics[:, 0]) >= self.minimum)

    def probabilities(self, statistics: np.ndarray) -> np.ndarray:
        """One row of three probabilities per case; one third each when the sun is low."""
        result = np.full((len(statistics), STATES), 1 / STATES)
        usable = self._usable(statistics)
        result[usable] = self.mixture.predict_proba(self.scaler.transform(statistics[usable]))
        return result

    @property
    def kinds(self) -> dict:
        """Which state number is which kind of hour.

        The state with the lowest mean level is called overcast. Of the other two, the one with the
        larger spread within the hour is called variable, and the last one clear.
        """
        level, spread = self.scaler.inverse_transform(self.mixture.means_)[:, :2].T
        overcast = int(np.argmin(level))
        rest = [state for state in range(STATES) if state != overcast]
        variable = max(rest, key=lambda state: spread[state])
        clear = next(state for state in rest if state != variable)
        return {"overcast": overcast, "variable cloud": variable, "clear": clear}

    def labels(self, statistics: np.ndarray) -> np.ndarray:
        """The most probable state, 0 to 2, or LOW_SUN."""
        result = np.full(len(statistics), LOW_SUN)
        usable = self._usable(statistics)
        result[usable] = self.mixture.predict(self.scaler.transform(statistics[usable]))
        return result
