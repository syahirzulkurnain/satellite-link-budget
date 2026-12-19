from math import isfinite, log10

def finite(value: float, name: str) -> float:
    if not isinstance(value, (int, float)) or isinstance(value, bool) or not isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    return float(value)

def positive(value: float, name: str) -> float:
    value = finite(value, name)
    if value <= 0:
        raise ValueError(f"{name} must be positive")
    return value

def nonnegative(value: float, name: str) -> float:
    value = finite(value, name)
    if value < 0:
        raise ValueError(f"{name} must be nonnegative")
    return value

def fraction(value: float, name: str) -> float:
    value = positive(value, name)
    if value > 1:
        raise ValueError(f"{name} must be at most 1")
    return value

def db10(value: float) -> float:
    return 10 * log10(positive(value, "linear ratio"))

def watts_to_dbw(watts: float) -> float:
    return db10(watts)

def dbw_to_watts(dbw: float) -> float:
    return 10 ** (finite(dbw, "dBW") / 10)

def dbw_to_dbm(dbw: float) -> float:
    return finite(dbw, "dBW") + 30

def ghz_to_hz(ghz: float) -> float:
    return positive(ghz, "frequency GHz") * 1e9

def mhz_to_hz(mhz: float) -> float:
    return positive(mhz, "bandwidth MHz") * 1e6

def mbps_to_bps(mbps: float) -> float:
    return positive(mbps, "rate Mbps") * 1e6
