from dataclasses import dataclass
from typing import Literal
from .units import nonnegative, watts_to_dbw, finite
from .antenna import dish_gain_dbi
from .constants import SI, Constants

@dataclass(frozen=True)
class Feeder:
    """Use direct total loss OR component values (not both)."""
    direct_loss_db: float | None = None
    length_m: float = 0
    loss_db_per_m: float = 0
    filter_loss_db: float = 0
    connector_count: int = 0
    connector_loss_db: float = 0

    def loss_db(self) -> float:
        length = nonnegative(self.length_m, "feeder length")
        rate = nonnegative(self.loss_db_per_m, "loss rate")
        filt = nonnegative(self.filter_loss_db, "filter loss")
        connector = nonnegative(self.connector_loss_db, "connector loss")
        if type(self.connector_count) is not int or self.connector_count < 0:
            raise ValueError("connector count must be a nonnegative integer")
        if self.direct_loss_db is not None:
            if any((length, rate, filt, self.connector_count, connector)):
                raise ValueError("choose direct feeder loss OR component inputs")
            return nonnegative(self.direct_loss_db, "direct feeder loss")
        return length * rate + filt + self.connector_count * connector

@dataclass(frozen=True)
class Transmitter:
    power_w: float
    backoff_db: float
    power_basis: Literal["saturated", "operating"]
    frequency_hz: float
    dish_diameter_m: float
    aperture_efficiency: float
    feeder: Feeder

@dataclass(frozen=True)
class TransmitResult:
    operating_power_dbw: float
    feeder_loss_db: float
    antenna_gain_dbi: float
    eirp_dbw: float

def operating_power_dbw(power_w: float, backoff_db: float, basis: str) -> float:
    p = watts_to_dbw(power_w)
    obo = nonnegative(backoff_db, "OBO")
    if basis == "operating":
        if obo != 0:
            raise ValueError("operating power already includes backoff; enter zero OBO")
        return p
    if basis == "saturated":
        return p - obo
    raise ValueError("power basis must be saturated or operating")

def eirp_dbw(power_dbw: float, loss_db: float, gain_dbi: float) -> float:
    return finite(power_dbw, "power") - nonnegative(loss_db, "feeder loss") + finite(gain_dbi, "gain")

def transmit_chain(tx: Transmitter, constants: Constants = SI) -> TransmitResult:
    p = operating_power_dbw(tx.power_w, tx.backoff_db, tx.power_basis)
    loss = tx.feeder.loss_db()
    gain = dish_gain_dbi(tx.dish_diameter_m, tx.aperture_efficiency, tx.frequency_hz, constants)
    return TransmitResult(p, loss, gain, eirp_dbw(p, loss, gain))
