import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import physics as P  # noqa: E402


def test_unit_conversion():
    assert abs(P.AUD2_TO_MS2 - 20.04) < 0.01


def test_spec_example_A1_1e11():
    # SETI Commons spec: A1 = 1e-11 au/d^2 -> A/m = 4.4e-5 m^2/kg for rho = 0
    assert abs(P.area_to_mass(1e-11) - 4.4e-5) < 0.05e-5


def test_spec_null_rock():
    # A/m = 3/(4 rho R) = 7.5e-5 m^2/kg for R = 5 m at 2000 kg/m^3; inverse gives the density back
    assert abs(3 / (4 * 2000 * 5) - 7.5e-5) < 1e-12
    assert abs(P.bulk_density(7.5e-5, 10.0) - 2000) < 1e-6


def test_diameter_H():
    assert abs(P.diameter_m(15.0, 0.25) - 1329e3 / 0.5 * 1e-3) < 1e-6


def test_density_increases_with_albedo():
    am = 1e-4
    d = [P.bulk_density(am, P.diameter_m(28, p)) for p in P.ALBEDOS]
    assert d[0] < d[1] < d[2]


def test_g_normalisation():
    assert abs(P.g_at_1au() - 1) < 1e-12
    assert abs(P.g_at_1au(0.1112620426, 2.808, 2.15, 5.093, 4.6142) - 1) < 0.01  # Marsden comet law


def test_nonpositive_A1_gives_nan():
    assert math.isnan(P.bulk_density(-1e-5, 5.0))
    assert math.isnan(P.bulk_density(0.0, 5.0))


def test_yarkovsky_ceiling_is_phi():
    H = 20.0
    R = P.diameter_m(H, 0.5) / 2
    phi = 3 * P.S_OVER_C / (4 * R * 1000) / P.AUD2_TO_MS2
    assert abs(P.yarkovsky_max_aud2(H) - phi) < 1e-25
    # Bennu (H ~ 20.2, A2 ~ -4.5e-14) is far below the ceiling
    assert 4.5e-14 < P.yarkovsky_max_aud2(20.2)


def test_rho_max_A2_inverse_of_ceiling():
    H = 22.0
    D = P.diameter_m(H, 0.5)
    amax = P.yarkovsky_max_aud2(H)
    assert abs(P.rho_max_from_A2(amax, D) - 1000) < 1e-6


def test_findorb_amr_roundtrip():
    # Find_Orb AMR 0.01 m2/kg -> A1 -> our A/m within 0.2% (4.534e-6 vs 4.54e-6)
    am = P.area_to_mass(P.findorb_amr_to_a1(0.01))
    assert abs(am / 0.01 - 1) < 0.002


def test_dsh():
    o = {"q": 1.0, "e": 0.1, "i": 5.0, "om": 10.0, "w": 20.0}
    assert P.d_sh(o, o) == 0
    assert abs(P.d_sh(o, {**o, "om": 370.0})) < 1e-9          # node wrap
    assert abs(P.d_sh(o, {**o, "om": 350.0}) - P.d_sh(o, {**o, "om": 30.0})) < 1e-9  # symmetric +/-20 deg
    assert abs(P.d_sh(o, {**o, "e": 0.2}) - 0.1) < 1e-12
