from dataclasses import dataclass
from math import log2
from .units import positive, fraction, nonnegative

@dataclass(frozen=True)
class Modem:
    net_rate_bps: float
    modulation_order: int
    fec_rate: float
    control_efficiency: float
    framing_efficiency: float
    rolloff: float
    guard_fraction: float

@dataclass(frozen=True)
class ModemResult:
    bits_per_symbol: float
    gross_rate_bps: float
    symbol_rate_baud: float
    occupied_bandwidth_hz: float
    allocated_bandwidth_hz: float

def modem_rates(modem: Modem) -> ModemResult:
    net = positive(modem.net_rate_bps, "net rate")
    m = modem.modulation_order
    if type(m) is not int or m < 2 or m & (m-1):
        raise ValueError("modulation order must be a power of two, at least 2")
    gross = net / (fraction(modem.fec_rate, "FEC rate") *
                   fraction(modem.control_efficiency, "control efficiency") *
                   fraction(modem.framing_efficiency, "framing efficiency"))
    roll = nonnegative(modem.rolloff, "rolloff")
    if roll > 1:
        raise ValueError("rolloff must be between 0 and 1")
    sym = gross/log2(m)
    occupied = sym*(1+roll)
    return ModemResult(log2(m), gross, sym, occupied, occupied*(1+nonnegative(modem.guard_fraction, "guard fraction")))
