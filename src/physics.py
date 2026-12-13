"""Frozen physics for the area-to-mass screen (see FREEZE.md)."""
import math

AU_M = 149597870700.0
DAY_S = 86400.0
AUD2_TO_MS2 = AU_M / DAY_S**2          # 20.0399 m/s^2 per au/d^2
S_OVER_C = 4.54e-6                     # N/m^2 at 1 au (S = 1361 W/m^2), SETI Commons spec
FINDORB_SRP1AU = 2.2654e-7             # au/d^2 per (m^2/kg), Find_Orb constant.h (absorber, 1361 W/m^2)
ALBEDOS = (0.03, 0.15, 0.5)
PHASE_INTEGRAL_G015 = 0.290 + 0.684 * 0.15   # q for G = 0.15
RHO_FLAG_A1 = 500.0                    # kg/m^3 (0.5 g/cm^3)
RHO_YARKO = 1000.0                     # kg/m^3 (1 g/cm^3)
NSIG_A2 = 3.0


def diameter_m(H, p):
    """D = 1329 km / sqrt(p) * 10^(-H/5), in metres."""
    return 1329e3 / math.sqrt(p) * 10 ** (-H / 5.0)


def g_at_1au(ALN=1.0, R0=1.0, NM=2.0, NN=0.0, NK=0.0):
    """JPL g(r) = ALN (r/R0)^-NM (1 + (r/R0)^NN)^-NK evaluated at r = 1 au."""
    x = 1.0 / R0
    return ALN * x ** (-NM) * (1.0 + x ** NN) ** (-NK)


def lambert_factor(p):
    """1 + 4 A_B / 9 with A_B = q p."""
    return 1.0 + 4.0 * PHASE_INTEGRAL_G015 * p / 9.0


def area_to_mass(a1_aud2, refl_factor=1.0):
    """A/m [m^2/kg] from radial acceleration at 1 au [au/d^2]; refl_factor = (1 + rho_refl)."""
    return a1_aud2 * AUD2_TO_MS2 / (refl_factor * S_OVER_C)


def bulk_density(a_over_m, D_m):
    """rho = 3 / (4 R (A/m)) [kg/m^3] for a sphere of diameter D."""
    if a_over_m is None or a_over_m <= 0:
        return float("nan")
    return 3.0 / (4.0 * (D_m / 2.0) * a_over_m)


def yarkovsky_max_aud2(H, rho=RHO_YARKO, p=0.5):
    """xi = 1 ceiling: a_t <= Phi = (3/(4 R rho)) S/c, at 1 au, in au/d^2."""
    R = diameter_m(H, p) / 2.0
    return 3.0 * S_OVER_C / (4.0 * R * rho) / AUD2_TO_MS2


def rho_max_from_A2(A2_aud2, D_m):
    """Largest bulk density for which |A2| is reachable with xi = 1 [kg/m^3]."""
    if A2_aud2 == 0:
        return float("inf")
    return 3.0 * S_OVER_C / (4.0 * (D_m / 2.0) * abs(A2_aud2) * AUD2_TO_MS2)


def findorb_amr_to_a1(amr):
    return amr * FINDORB_SRP1AU


def d_sh(o1, o2):
    """Southworth & Hawkins (1963) D criterion. o = dict(q, e, i, om, w), angles in degrees, q in au."""
    r = math.radians
    e1, e2, q1, q2 = o1["e"], o2["e"], o1["q"], o2["q"]
    i1, i2 = r(o1["i"]), r(o2["i"])
    dO = r(((o2["om"] - o1["om"] + 180.0) % 360.0) - 180.0)
    s_I2 = (2 * math.sin((i2 - i1) / 2)) ** 2 + math.sin(i1) * math.sin(i2) * (2 * math.sin(dO / 2)) ** 2
    s_I2 = max(s_I2, 0.0)
    I21 = 2 * math.asin(min(1.0, math.sqrt(s_I2) / 2))
    arg = math.cos((i2 + i1) / 2) * math.sin(dO / 2) / math.cos(I21 / 2)
    Pi21 = r(o2["w"] - o1["w"]) + 2 * math.asin(max(-1.0, min(1.0, arg)))
    D2 = (e2 - e1) ** 2 + (q2 - q1) ** 2 + s_I2 + ((e2 + e1) * math.sin(Pi21 / 2)) ** 2
    return math.sqrt(D2)
