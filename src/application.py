"""JSON-friendly adapter for the local training UI; no file or network access."""
from dataclasses import asdict
from .constants import SI
from .antenna import dish_gain_dbi
from .geometry import EarthStation, GeoSatellite, geo_geometry
from .transmitter import Transmitter, Feeder
from .receiver import Receiver, system_temperature_input_k
from .scpc import SatelliteTransmitter, SatelliteCoverageEirp
from .propagation import PathLosses
from .modem import Modem, modem_rates
from .extended import LinkScenario, calculate_extended
from .orbit import OrbitalElements, calculate_orbit, construction_stages, orbit_points, EARTH_RADIUS_KM
from .units import finite

MODES={"scpc","scov","mc","mcov","ret"}

LABELS={"gLat":"Earth station / gateway latitude","gLon":"Earth station / gateway longitude","tLat":"Terminal latitude","tLon":"Terminal longitude","satLon":"Satellite longitude","alt":"Altitude (km)","power":"Transmit power (W)","ulLoss":"Additional uplink losses (dB)","dlLoss":"Additional downlink losses (dB)","satOBO":"Satellite OBO (dB)","noise":"Receiver noise bandwidth (MHz)","tp":"Transponder bandwidth (MHz)"}
def number(data,key):
    if key not in data: raise ValueError(f"Missing input: {key}")
    value=finite(data[key],LABELS.get(key,key))
    if key in ("gLat","tLat") and abs(value)>90: raise ValueError(f"{LABELS[key]} must be between -90 and 90 degrees")
    if key in ("gLon","tLon","satLon") and abs(value)>180: raise ValueError(f"{LABELS[key]} must be between -180 and 180 degrees")
    if key=="alt" and value<=0: raise ValueError("Altitude (km) must be greater than zero")
    if abs(value)>1e12: raise ValueError(f"{key}: numeric input exceeds training range")
    return value

def integer(data,key):
    n=number(data,key)
    if n!=int(n): raise ValueError(f"{key} must be an integer")
    return int(n)

def geometry_view(result):
    return {"gamma":result.central_angle_deg,"d":result.slant_range_km,
            "el":result.elevation_deg,"az":result.azimuth_deg,"visible":result.visible}

def geometry_payload(s):
    n=lambda k:number(s,k)
    return geometry_view(geo_geometry(EarthStation(n("gLat"),n("gLon")),GeoSatellite(n("satLon"),n("alt"))))

def link_payload(mode,s):
    if mode not in MODES: raise ValueError("Unknown link mode")
    n=lambda k:number(s,k)
    mc=mode in {"mc","mcov","ret"};map_input=mode in {"scov","mcov","ret"};ret=mode=="ret"
    geo=GeoSatellite(n("satLon"),n("alt"))
    gateway=EarthStation(n("gLat"),n("gLon"));terminal=EarthStation(n("tLat"),n("tLon"))
    txsite,rxsite=(terminal,gateway) if ret else (gateway,terminal)
    if s.get("feedBasis","direct")=="components":
        feed=Feeder(length_m=n("txLen"),loss_db_per_m=n("txAtten"),filter_loss_db=n("txFilter"),
                    connector_count=integer(s,"txConn"),connector_loss_db=n("txConnLoss"))
    elif s.get("feedBasis","direct")=="direct":
        feed=Feeder(direct_loss_db=n("feed"))
    else: raise ValueError("Unknown feeder input mode")
    basis=s.get("powerBasis","operating" if ret else "saturated")
    if n("power")<=0: raise ValueError("Transmit power must be greater than 0 W")
    tx=Transmitter(n("power"),0 if basis=="operating" else n("obo"),basis,n("txF")*1e9,n("txD"),n("txEff"),feed)
    def rx_temperature(prefix):
        if s.get(prefix+"Basis","system")=="chain":
            return system_temperature_input_k(n(prefix+"Ta"),n(prefix+"Feeder"),n(prefix+"Phys"),n(prefix+"Lna"))
        if s.get(prefix+"Basis","system")!="system": raise ValueError("Unknown receiver temperature mode")
        return n("satT" if prefix=="satRx" else "rxT")
    if map_input:
        sat_receiver=Receiver(specified_gt_dbk=n("mapGT"))
        basis_map=s.get("mapBasis")
        sat_tx=SatelliteCoverageEirp(n("mapEIRP"),n("rxF")*1e9,basis_map,0 if basis_map=="operating" else n("satOBO"))
    else:
        sat_receiver=Receiver(antenna_gain_dbi=n("satGain"),system_temperature_k=rx_temperature("satRx"))
        sat_tx=SatelliteTransmitter(n("satPower"),n("satOBO"),"saturated",n("rxF")*1e9,n("satFeed"),n("satTxGain"))
    terminal_receiver=Receiver(dish_diameter_m=n("rxD"),aperture_efficiency=n("rxEff"),system_temperature_k=rx_temperature("rx"))
    def losses(prefix):
        # Legacy aggregate field is accepted only if explicit components were not supplied.
        keys=[prefix+k for k in ("Atm","Rain","Pol","Point")]
        if any(k in s for k in keys):
            return PathLosses(*(n(k) for k in keys))
        if n(prefix+"Loss")<0: raise ValueError("Additional "+("uplink" if prefix=="ul" else "downlink")+" losses must be nonnegative")
        return PathLosses(atmosphere_db=n(prefix+"Loss"))
    modem=Modem(n("net")*1e6,integer(s,"mod"),n("fec"),n("control"),n("framing"),n("roll"),n("guard"))
    # Preserve legacy API defaults; the UI explicitly selects the occupied basis.
    basis_noise=s.get("noiseBasis","occupied" if mc else "explicit")
    tp=n("tp")*1e6
    if tp<=0: raise ValueError("Transponder bandwidth must be greater than 0 MHz")
    rates=modem_rates(modem)
    if basis_noise=="occupied": bn=rates.occupied_bandwidth_hz
    elif basis_noise=="transponder": bn=tp
    elif basis_noise=="explicit": bn=n("noise")*1e6
    else: raise ValueError("Unknown noise bandwidth reference")
    if bn<=0: raise ValueError("Receiver noise bandwidth must be greater than 0 MHz")
    if mc and rates.occupied_bandwidth_hz>tp:
        # No physically defined >100% power share. Do not fabricate link outputs.
        return {"mc":mc,"map":map_input,"ret":ret,"tx":{},"rx":{},
                "valid":True,"visible":None,"fit":False,"verdict":"BANDWIDTH_EXCEEDS_TRANSPONDER",
                "bw":rates.occupied_bandwidth_hz/1e6,"allocated":rates.allocated_bandwidth_hz/1e6,
                "nb":bn/1e6,"noiseBasis":basis_noise,"tp":tp/1e6,
                "error":"Occupied carrier bandwidth exceeds transponder bandwidth. No valid power allocation."}
    scenario=LinkScenario(geo,txsite,rxsite,tx,sat_receiver,sat_tx,terminal_receiver,
                          losses("ul"),losses("dl"),modem,tp,bn,
                          n("req"),"return" if ret else "forward","multi" if mc else "scpc")
    r=calculate_extended(scenario,SI)
    rx_gain = dish_gain_dbi(n("rxD"),n("rxEff"),n("rxF")*1e9)
    out={
        "mc":mc,"map":map_input,"ret":ret,"tx":geometry_view(r.uplink_geometry),"rx":geometry_view(r.downlink_geometry),
        "txGain":r.gateway_transmit.antenna_gain_dbi,"p":r.gateway_transmit.operating_power_dbw,
        "feed":r.gateway_transmit.feeder_loss_db,"eirp":r.gateway_transmit.eirp_dbw,
        "uFS":r.uplink_fspl_db,"dFS":r.downlink_fspl_db,"ulLoss":r.uplink_other_losses_db,"dlLoss":r.downlink_other_losses_db,
        "sgt":r.satellite_gt_dbk,"rate":r.modem.gross_rate_bps/1e6,"sym":r.modem.symbol_rate_baud/1e6,
        "bw":r.modem.occupied_bandwidth_hz/1e6,"allocated":r.modem.allocated_bandwidth_hz/1e6,
        "nb":r.receiver_noise_bandwidth_hz/1e6,"se":r.full_transponder_eirp_dbw,"share":r.power_share_adjustment_db,
        "per":r.satellite_eirp_dbw,"isoUp":r.uplink_isotropic_carrier_dbw,"isoDn":r.downlink_isotropic_carrier_dbw,
        "rxGain":rx_gain,"rgt":r.terminal_gt_dbk,"u":r.uplink_cn0_dbhz,"d":r.downlink_cn0_dbhz,
        "uCN":r.uplink_cn_db,"dCN":r.downlink_cn_db,"total":r.total_cn0_dbhz,"cn":r.total_cn_db,
        "eb":r.available_ebn0_db,"margin":r.link_margin_db,"req":r.required_ebn0_db,
        "valid":True,"visible":r.geometry_visible,"fit":r.bandwidth_fits,"verdict":r.verdict,
        "noiseBasis":basis_noise,"tp":tp/1e6}
    if not (r.geometry_visible and r.bandwidth_fits):
        for key in ("u","d","uCN","dCN","total","cn","eb","margin"): out[key]=None
    return out

def orbit_payload(s):
    n=lambda k:number(s,k)
    el=OrbitalElements(n("raan"),n("inc"),n("arg"),n("e"),n("nu"),n("a"))
    try:
        result=calculate_orbit(el)
    except ValueError as exc:
        if s.get("previewInvalid") is not True or str(exc)!="perigee intersects or touches the model Earth":
            raise
        # A mathematical ellipse only, not an admissible physical orbit.
        # Lower radius is used solely to sample the rejected curve; no period/speed or valid orbit result.
        rp=el.semi_major_axis_km*(1-el.eccentricity)
        return {"valid":False,"error":str(exc),"earth_radius_km":EARTH_RADIUS_KM,
                "perigee_radius_km":rp,"minimum_a_km":EARTH_RADIUS_KM/(1-el.eccentricity),
                "apogee_radius_km":el.semi_major_axis_km*(1+el.eccentricity),
                "rejected_points":orbit_points(el,180,earth_radius_km=rp/2)}
    stages=construction_stages(el,180)
    return {"valid":True,"result":asdict(result),"stages":[asdict(stage) for stage in stages]}
