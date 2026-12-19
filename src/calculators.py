"""Catalog of standalone training calculations. SI conversions and validated core
functions are reused; only elementary display-only formulas are added here."""
from math import pi, log2, log10, cos, sin, radians, isfinite
from .constants import SI
from .units import (finite, positive, nonnegative, fraction, db10, watts_to_dbw,
                    dbw_to_watts, dbw_to_dbm, ghz_to_hz, mhz_to_hz, mbps_to_bps)
from .antenna import wavelength_m, dish_gain_dbi
from .transmitter import Feeder, operating_power_dbw, eirp_dbw
from .receiver import noise_temperature_k, system_temperature_input_k, figure_of_merit_dbk
from .propagation import PathLosses, free_space_loss_db, isotropic_carrier_dbw
from .link import carrier_to_noise_density_dbhz, carrier_to_noise_db, combine_cn0_dbhz, ebn0_db
from .modem import Modem, modem_rates
from .geometry import EarthStation, GeoSatellite, geo_geometry
from .orbit import OrbitalElements, calculate_orbit, EARTH_MU_KM3_S2, EARTH_RADIUS_KM

CATALOG={}
FUNCTIONS={}
def F(key,label,unit,default):
    return dict(key=key,label=label,unit=unit,default=default)
def R(label,value,unit,working):
    if isinstance(value,(int,float)) and not isinstance(value,bool) and not isfinite(value):
        raise ValueError("Result outside the supported numeric range")
    return dict(label=label,value=value,unit=unit,working=working)
def n(x): return format(x,'.6g')
def add(key,category,title,fields,formulas,note,fn):
    CATALOG[key]=dict(id=key,category=category,title=title,fields=fields,formulas=formulas,note=note)
    FUNCTIONS[key]=fn
def catalog_payload():
    return [{**c,"outputs":[{"label":r["label"],"unit":r["unit"]} for r in
            calculator_payload(c["id"],{f["key"]:f["default"] for f in c["fields"]})["results"]]}
            for c in CATALOG.values()]
# Validate the named UI quantity before handing it to shared engine functions.
_POSITIVE = {"power": {"w"}, "op_power": {"w"}, "gt": {"t"},
             "occupied": {"r"}, "allocated": {"b"}, "geometry": {"h"}}
_NONNEGATIVE = {"losses": {"a", "r", "p", "t"}}
def calculator_payload(key,inputs):
    if not isinstance(key,str) or key not in CATALOG: raise ValueError("Unknown calculator")
    if not isinstance(inputs,dict): raise ValueError("Expected calculator inputs")
    values=[]
    for f in CATALOG[key]['fields']:
        v=finite(inputs.get(f['key']),f['label'])
        if abs(v)>1e9: raise ValueError(f"{f['label']} exceeds the supported training input range")
        label = f"{f['label']} ({f['unit']})" if f['unit'] else f['label']
        if f['key'] in _POSITIVE.get(key, ()):
            positive(v, label)
        if f['key'] in _NONNEGATIVE.get(key, ()):
            nonnegative(v, label)
        if key == "geometry" and f['key'] in ("lat", "lon", "slon"):
            limit = 90 if f['key'] == "lat" else 180
            if not -limit <= v <= limit:
                raise ValueError(f"{f['label']} must be between {-limit} and {limit} degrees")
        values.append(v)
    return dict(id=key,results=FUNCTIONS[key](*values))
def integer(x,label):
    if x!=int(x): raise ValueError(f"{label} must be an integer")
    return int(x)
RF="RF & antennas"; TX="Transmit system"; PROP="Propagation"; RX="Receiver & noise"
LINK="Link performance"; MODEM="Modulation & bandwidth"; ORBIT="Orbital mechanics"; GEO="Satellite geometry"

add("power", RF,"Power conversion",[F("w","Power","W",20)],
    ["P(dBW) = 10 log₁₀(P(W))","P(dBm) = P(dBW) + 30"],"Absolute power, referenced to 1 W or 1 mW.",
    lambda w:[R("Power",watts_to_dbw(w),"dBW",f"10 log₁₀({n(w)})"),R("Power",dbw_to_dbm(watts_to_dbw(w)),"dBm",f"{n(watts_to_dbw(w))} + 30")])
add("dbw",RF,"Convert dBW to watts",[F("p","Power","dBW",13)],
    ["P(W) = 10^(P(dBW)/10)","P(dBm) = P(dBW) + 30"],"Absolute power.",
    lambda p:[R("Power",dbw_to_watts(p),"W",f"10^({n(p)}/10)"),R("Power",dbw_to_dbm(p),"dBm",f"{n(p)} + 30")])
add("dbm",RF,"Convert dBm to watts",[F("p","Power","dBm",43)],
    ["P(dBW) = P(dBm) − 30","P(W) = 10^(P(dBW)/10)"],"Absolute power.",
    lambda p:[R("Power",p-30,"dBW",f"{n(p)} − 30"),R("Power",dbw_to_watts(p-30),"W",f"10^(({n(p)} − 30)/10)")])
add("wavelength",RF,"Wavelength",[F("f","Frequency","GHz",12)],
    ["λ = c/f"],"c = 299 792 458 m/s; GHz is converted to Hz.",
    lambda f:[R("Wavelength",wavelength_m(ghz_to_hz(f)),"m",f"299792458 / ({n(f)} × 10⁹)")])
def gain(d,e,f):
    l=wavelength_m(ghz_to_hz(f))
    return [R("Wavelength",l,"m",f"299792458 / ({n(f)} × 10⁹)"),R("Antenna gain",dish_gain_dbi(d,e,ghz_to_hz(f)),"dBi",f"10 log₁₀[{n(e)} × (π × {n(d)} / {n(l)})²]")]
add("gain",RF,"Parabolic antenna gain",[F("d","Dish diameter","m",1.2),F("eta","Aperture efficiency","fraction",.65),F("f","Frequency","GHz",12)],
    ["λ = c/f","G = 10 log₁₀[η(πD/λ)²]"],"Efficiency is a fraction (0 < η ≤ 1), not percentage.",gain)
def hpbw(d,f):
    l=wavelength_m(ghz_to_hz(f))
    return [R("Estimated HPBW (approx.)",70*l/positive(d,"dish diameter"),"°",f"70 × {n(l)} / {n(d)}")]
add("hpbw",RF,"Approximate antenna beamwidth",[F("d","Dish diameter","m",1.2),F("f","Frequency","GHz",11.7)],
    ["HPBW ≈ 70 λ/D"],"Training approximation from the course convention; actual beamwidth depends on aperture illumination and antenna design.",hpbw)

add("op_power",TX,"Saturated power and output back-off",[F("w","Saturated power","W",100),F("obo","Output back-off","dB",1)],
    ["Poperating = 10 log₁₀(Psat,W) − OBO"],"Already-operating power must not have OBO subtracted again; use power conversion for that case.",
    lambda w,o:[R("Operating power",operating_power_dbw(w,o,"saturated"),"dBW",f"10 log₁₀({n(w)}) − {n(o)}")])
add("feeder",TX,"Feeder loss components",[F("l","Cable length","m",25),F("rate","Cable loss","dB/m",.04),F("filter","Filter loss","dB",.3),F("count","Connector count","",2),F("conn","Loss per connector","dB",.1)],
    ["Lfeed = length × cable loss + filter loss + connector count × connector loss"],"Use component total OR direct measured loss, not both.",
    lambda l,r,f,c,k:[R("Feeder loss",Feeder(length_m=l,loss_db_per_m=r,filter_loss_db=f,connector_count=integer(c,"connector count"),connector_loss_db=k).loss_db(),"dB",f"{n(l)} × {n(r)} + {n(f)} + {n(c)} × {n(k)}")])
add("eirp",TX,"Equivalent isotropic radiated power",[F("p","Operating power","dBW",19),F("loss","Feeder loss","dB",1.5),F("g","Transmit antenna gain","dBi",49.19)],
    ["EIRP = Poperating − Lfeed + Gtx"],"Use operating power (after back-off). Same formula for gateway, terminal or satellite.",
    lambda p,l,g:[R("EIRP",eirp_dbw(p,l,g),"dBW",f"{n(p)} − {n(l)} + {n(g)}")])
add("fspl",PROP,"Free-space path loss",[F("d","Slant range","km",35808.9),F("f","Frequency","GHz",14.2)],
    ["FSPL = 20 log₁₀(4πd/λ)"],"Distance is converted from km to m; frequency to Hz.",
    lambda d,f:[R("FSPL",free_space_loss_db(positive(d,"slant range")*1000,ghz_to_hz(f)),"dB",f"20 log₁₀(4π × {n(d)} × 1000 / {n(wavelength_m(ghz_to_hz(f)))})")])
add("losses",PROP,"Additional propagation losses",[F("a","Atmospheric loss","dB",.5),F("r","Rain loss","dB",2),F("p","Polarisation loss","dB",.2),F("t","Pointing loss","dB",.3)],
    ["Lother = Latm + Lrain + Lpol + Lpoint"],"Supply known nonnegative losses; no attenuation prediction or availability model.",
    lambda a,r,p,t:[R("Additional losses",PathLosses(a,r,p,t).total_db(),"dB",f"{n(a)} + {n(r)} + {n(p)} + {n(t)}")])
add("carrier",PROP,"Isotropic-equivalent received carrier",[F("e","EIRP","dBW",66.69),F("fs","FSPL","dB",206.57),F("l","Other losses","dB",1)],
    ["Ciso = EIRP − FSPL − Lother"],"Not actual RF power at a receive flange; receive gain and losses require the stated reference plane.",
    lambda e,f,l:[R("Isotropic carrier",isotropic_carrier_dbw(e,nonnegative(f,"FSPL"),l),"dBW",f"{n(e)} − {n(f)} − {n(l)}")])
add("nf",RX,"Noise figure to equivalent noise temperature",[F("nf","Noise figure","dB",1),F("t","Reference temperature","K",290)],
    ["Te = Tref(10^(NF/10) − 1)"],"Reference temperature is normally 290 K in this training model.",
    lambda nf,t:[R("Equivalent noise temperature",noise_temperature_k(nf,t),"K",f"{n(t)} × (10^({n(nf)}/10) − 1)")])
def noise_chain(ta,ld,tp,tl):
    result=system_temperature_input_k(ta,ld,tp,tl)
    L=10**(ld/10)
    return [R("Linear feeder loss",L,"ratio",f"10^({n(ld)}/10)"),
            R("System noise temperature",result,"K",f"{n(ta)} + ({n(L)} − 1) × {n(tp)} + {n(L)} × {n(tl)}")]
add("temperature",RX,"Receiver system noise temperature",[F("ta","Antenna temperature","K",80),F("loss","Receive feeder loss","dB",.3),F("tp","Feeder physical temperature","K",290),F("tl","LNA equivalent temperature","K",45)],
    ["L = 10^(Lfeed/10)","Tsys = TA + (L − 1)Tphys + L × TLNA"],"All temperatures referred to the antenna input BEFORE the feeder; use antenna gain at the same plane for G/T. Not the legacy post-feeder temperature convention.",noise_chain)
add("gt",RX,"Receiver figure of merit",[F("g","Receive antenna gain","dBi",45.37),F("t","System temperature","K",150)],
    ["G/T = G − 10 log₁₀(Tsys)"],"Gain and noise temperature must use the same reference plane.",
    lambda g,t:[R("G/T",figure_of_merit_dbk(g,t),"dB/K",f"{n(g)} − 10 log₁₀({n(t)})")])
def share(b,tp,e):
    frac=fraction(positive(b,"occupied bandwidth")/positive(tp,"transponder bandwidth"),"carrier power fraction")
    adj=db10(frac)
    return [R("Carrier power fraction",100*frac,"%",f"100 × {n(b)}/{n(tp)}"),R("Power-sharing adjustment",adj,"dB",f"10 log₁₀({n(b)}/{n(tp)})"),R("Carrier EIRP",e+adj,"dBW",f"{n(e)} + ({n(adj)})")]
add("share",TX,"Equal-PSD satellite power sharing",[F("b","Occupied bandwidth","MHz",6.87),F("tp","Transponder bandwidth","MHz",36),F("e","Full operating EIRP","dBW",49.53)],
    ["p = Bocc/BTP","ΔP = 10 log₁₀(p)","EIRPcarrier = EIRPoperating + ΔP"],"Equal power spectral density assumption, 0 < p ≤ 1. Full EIRP is already backed off. No intermodulation model.",share)
add("cn0",LINK,"Carrier-to-noise density ratio",[F("c","Isotropic carrier","dBW",-140.88),F("gt","Receiver G/T","dB/K",9.56)],
    ["k_dB = 10 log₁₀(k / [1 W/(K·Hz)])","C/N₀ = Ciso + G/T − k_dB"],"k = 1.380649 × 10⁻²³ J/K. k_dB ≈ −228.599 dBW/(K·Hz); the positive correction is its numerical negative. Thermal noise only.",
    lambda c,g:[R("Boltzmann correction (−k_dB)",-db10(SI.boltzmann_j_k),"numeric dB correction",f"−10 log₁₀({SI.boltzmann_j_k})"),R("C/N₀",carrier_to_noise_density_dbhz(c,g),"dB-Hz",f"{n(c)} + {n(g)} + {n(-db10(SI.boltzmann_j_k))}")])
add("cn",LINK,"Carrier-to-noise ratio",[F("cn0","C/N₀","dB-Hz",94.79),F("b","Noise bandwidth","MHz",6.87)],
    ["C/N = C/N₀ − 10 log₁₀(Bnoise)"],"Noise bandwidth in Hz; compare only like reference bandwidths.",
    lambda c,b:[R("C/N",carrier_to_noise_db(c,mhz_to_hz(b)),"dB",f"{n(c)} − 10 log₁₀({n(b)} × 10⁶)")])
def combo(a,b,unit):
    return [R("Combined C/N₀" if unit=="dB-Hz" else "Combined C/N",combine_cn0_dbhz(a,b),unit,f"−10 log₁₀(10^(−({n(a)})/10) + 10^(−({n(b)})/10))")]
add("combined_cn0",LINK,"Combine uplink and downlink C/N₀",[F("u","Uplink C/N₀","dB-Hz",97.27),F("d","Downlink C/N₀","dB-Hz",98.41)],
    ["(C/N₀)total = −10 log₁₀(10^(−up/10) + 10^(−down/10))"],"Independent thermal noise contributions; do not add ratios directly in dB.",lambda a,b:combo(a,b,"dB-Hz"))
add("combined_cn",LINK,"Combine C/N ratios",[F("u","Uplink C/N","dB",28.9),F("d","Downlink C/N","dB",30.04)],
    ["(C/N)total = −10 log₁₀(10^(−up/10) + 10^(−down/10))"],"Both ratios must use the same noise bandwidth; thermal noise only.",lambda a,b:combo(a,b,"dB"))
add("ebn0",LINK,"Available Eb/N₀",[F("c","Combined C/N₀","dB-Hz",94.79),F("r","Net information rate","Mbps",8)],
    ["Eb/N₀ = (C/N₀)total − 10 log₁₀(Rnet)"],"Net information bits per second, not gross coded rate.",
    lambda c,r:[R("Available Eb/N₀",ebn0_db(c,mbps_to_bps(r)),"dB",f"{n(c)} − 10 log₁₀({n(r)} × 10⁶)")])
def margin(a,r):
    m=a-r
    return [R("Thermal link margin",m,"dB",f"{n(a)} − {n(r)}"),
            R("Threshold assessment","AT THRESHOLD" if abs(m)<=1e-9 else "POSITIVE" if m>0 else "NEGATIVE","","Sign of margin only; geometry and capacity not checked.")]
add("margin",LINK,"Link margin",[F("a","Available Eb/N₀","dB",25.76),F("r","Required Eb/N₀","dB",6.5)],
    ["Margin = Eb/N₀available − Eb/N₀required"],"Required threshold must be supplied for modem/MODCOD. Positive thermal margin alone does not establish visibility, capacity or availability.",margin)

def rates(net,m=4,fec=1,ctrl=1,frame=1,roll=0,guard=0):
    return modem_rates(Modem(mbps_to_bps(net),integer(m,"modulation order"),fec,ctrl,frame,roll,guard))
add("bits",MODEM,"Bits per symbol",[F("m","Modulation order M","",4)],
    ["b = log₂(M)"],"M is an integer power of two (2 BPSK, 4 QPSK, 8 8PSK, etc.).",
    lambda m:[R("Bits per symbol",rates(1,m).bits_per_symbol,"bits/symbol",f"log₂({n(m)})")])
add("gross",MODEM,"Gross coded data rate",[F("r","Net rate","Mbps",8),F("fec","FEC code rate","fraction",.75),F("ctrl","Control efficiency","fraction",.95),F("frame","Framing efficiency","fraction",.98)],
    ["Rgross = Rnet/(RFEC × ηctrl × ηframe)"],"All three factors are fractions in (0, 1].",
    lambda r,f,c,h:[R("Gross rate",rates(r,4,f,c,h).gross_rate_bps/1e6,"Mbps",f"{n(r)} / ({n(f)} × {n(c)} × {n(h)})")])
add("symbols",MODEM,"Symbol rate",[F("r","Gross coded rate","Mbps",11.46),F("m","Modulation order M","",4)],
    ["R_sym = Rgross/log₂(M)"],"Gross coded bit rate divided by bits per symbol.",
    lambda r,m:[R("Symbol rate",rates(r,m).symbol_rate_baud/1e6,"MBaud",f"{n(r)} / log₂({n(m)})")])
add("occupied",MODEM,"Occupied bandwidth",[F("r","Symbol rate","MBaud",5.73),F("a","Roll-off factor","fraction",.2)],
    ["Bocc = R_sym(1 + α)"],"Roll-off must be between 0 and 1; training raised-cosine bandwidth convention.",
    lambda r,a:[R("Occupied bandwidth",rates(r*2,4,roll=a).occupied_bandwidth_hz/1e6,"MHz",f"{n(r)} × (1 + {n(a)})")])
add("allocated",MODEM,"Allocated bandwidth",[F("b","Occupied bandwidth","MHz",6.87),F("g","Guard fraction","fraction",.05)],
    ["Ballocated = Bocc(1 + guard fraction)"],"Guard is an additional fraction of occupied bandwidth, not per-edge guard.",
    lambda b,g:[R("Allocated bandwidth",rates(b*2,4,guard=g).allocated_bandwidth_hz/1e6,"MHz",f"{n(b)} × (1 + {n(g)})")])
def geom(lat,lon,slon,h):
    r=geo_geometry(EarthStation(lat,lon),GeoSatellite(slon,h))
    re=SI.earth_radius_km; rs=re+h; signed=(slon-lon+180)%360-180; p=radians(lat); dl=radians(signed)
    east=rs*sin(dl); north=-rs*sin(p)*cos(dl); up=rs*cos(p)*cos(dl)-re
    return [R("Absolute wrapped longitude difference",r.longitude_difference_deg,"°",f"|wrap({n(slon)} − {n(lon)})|"),
            R("Central angle",r.central_angle_deg,"°",f"acos(cos({n(lat)}°) × cos({n(signed)}°))"),
            R("Slant range",r.slant_range_km,"km",f"√({n(rs)}² + {n(re)}² − 2 × {n(rs)} × {n(re)} × cos({n(r.central_angle_deg)}°))"),
            R("Elevation",r.elevation_deg,"°",f"atan2({n(up)}, √(({n(east)})² + ({n(north)})²))"),
            R("Azimuth",r.azimuth_deg,"°",f"wrap360(atan2({n(east)}, {n(north)}))" if r.azimuth_deg is not None else "Undefined at pole or zero horizontal projection."),
            R("Visibility","Above horizon" if r.visible else "Blocked / at horizon","","Elevation > 0°")]
add("geometry",GEO,"Satellite look angles and slant range",[F("lat","Station latitude","°",4),F("lon","Station longitude (east positive)","°",102),F("slon","Satellite longitude (east positive)","°",100),F("h","Satellite altitude","km",35786)],
    ["Δλ = wrap(λsat − λstation)","γ = acos(cos φ cos Δλ)","r_sat = Re + h; d = √(r_sat² + Re² − 2r_sat Re cos γ)","E = r_sat sin Δλ; N = −r_sat sin φ cos Δλ; U = r_sat cos φ cos Δλ − Re","Elevation = atan2(U, √(E² + N²)); Azimuth = wrap360(atan2(E,N))","Visible if elevation > 0°"],"Spherical Earth Re = 6378 km, equatorial satellite snapshot. Azimuth clockwise from north, undefined at poles/zenith. No horizon clearance or propagation model.",geom)
def orbit(a,e,i,O,w,v):
    r=calculate_orbit(OrbitalElements(O,i,w,e,v,a))
    rad=r.radius_km; u=w+v; mu=EARTH_MU_KM3_S2; re=EARTH_RADIUS_KM
    return [R("Radius at anomaly",rad,"km",f"{n(a)} × (1 − {n(e)}²)/(1 + {n(e)} cos({n(v)}°))"),
            R("Perigee radius",r.perigee_radius_km,"km",f"{n(a)} × (1 − {n(e)})"),R("Apogee radius",r.apogee_radius_km,"km",f"{n(a)} × (1 + {n(e)})"),
            R("Altitude",r.altitude_km,"km",f"{n(rad)} − {n(re)}"),
            R("Period",r.period_minutes,"min",f"2π √({n(a)}³ / {n(mu)}) / 60"),
            R("Speed",r.velocity_km_s,"km/s",f"√({n(mu)} × (2/{n(rad)} − 1/{n(a)}))"),
            R("ECI X",r.eci_x_km,"km",f"{n(rad)} × [cos({n(O)}°)cos({n(u)}°) − sin({n(O)}°)sin({n(u)}°)cos({n(i)}°)]"),
            R("ECI Y",r.eci_y_km,"km",f"{n(rad)} × [sin({n(O)}°)cos({n(u)}°) + cos({n(O)}°)sin({n(u)}°)cos({n(i)}°)]"),
            R("ECI Z",r.eci_z_km,"km",f"{n(rad)} × sin({n(u)}°)sin({n(i)}°)"),
            R("Geocentric latitude",r.geocentric_latitude_deg,"°",f"asin({n(r.eci_z_km)}/{n(rad)})"),
            R("Inertial longitude",r.inertial_longitude_deg,"°",f"atan2({n(r.eci_y_km)}, {n(r.eci_x_km)})" if r.inertial_longitude_deg is not None else "Undefined at pole.")]
add("orbit",ORBIT,"Keplerian orbital quantities",[F("a","Semi-major axis","km",10000),F("e","Eccentricity","fraction",.3),F("i","Inclination","°",45),F("raan","RAAN","°",60),F("arg","Argument of perigee","°",30),F("nu","True anomaly","°",120)],
    ["r = a(1 − e²)/(1 + e cos ν)","rp = a(1 − e); ra = a(1 + e); h = r − Re","Period = 2π√(a³/μ)/60 (min)","v = √[μ(2/r − 1/a)]","u = ω + ν; X = r(cos Ω cos u − sin Ω sin u cos i)","Y = r(sin Ω cos u + cos Ω sin u cos i); Z = r sin u sin i","Latitude = asin(Z/r); inertial longitude = atan2(Y,X)"],"Re = 6378 km; μ = 398600.4418 km³/s². Bound elliptic orbit above model Earth. Angles in degrees for display; ECI longitude is not Earth-fixed. No atmosphere, time propagation or perturbations.",orbit)
