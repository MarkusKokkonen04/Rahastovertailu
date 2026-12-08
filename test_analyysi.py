"""Testit laskuille, joihin README:n johtopäätökset nojaavat. Ajo: python test_analyysi.py"""

import numpy as np
import pandas as pd

from analyysi import SALKKU, salkun_arvo, suurin_arvonlasku


def test_suurin_arvonlasku():
    p = pd.Series([100, 120, 90, 130], index=pd.date_range("2024-01-01", periods=4))
    lasku, huippu, pohja, palautui = suurin_arvonlasku(p)
    assert np.isclose(lasku, -0.25)
    assert (huippu, pohja, palautui) == tuple(p.index[1:4])
    # Ei palautumista, jos hinta ei palaa huipulle.
    assert suurin_arvonlasku(p.iloc[:3])[3] is None


def test_salkku_tasapainotetaan_kuukauden_vaihteessa():
    osake, laina = SALKKU  # 60 % / 40 %
    paivat = pd.to_datetime(["2024-01-30", "2024-01-31", "2024-02-01"])
    # Osake +50 % tammikuussa, laina paikallaan; helmikuun 1. päivänä molemmat +10 %.
    hinnat = pd.DataFrame({osake: [100, 150, 165], laina: [100, 100, 110]}, index=paivat)
    arvo = salkun_arvo(hinnat)
    assert np.isclose(arvo.iloc[1], 0.6 * 1.5 + 0.4)          # 1,30: ei tasapainotusta kesken kuun
    assert np.isclose(arvo.iloc[2], arvo.iloc[1] * 1.1)       # 1.2. tasapainotettu salkku +10 %

    # Jos tasapainotus jäisi tekemättä, osakkeen paino olisi 0,9/1,3 ≈ 69 %. Tarkistetaan
    # painot tilanteella, jossa helmikuussa nousee vain osake.
    hinnat[laina] = [100, 100, 100]
    arvo = salkun_arvo(hinnat)
    assert np.isclose(arvo.iloc[2], 1.3 * (0.6 * 1.1 + 0.4))


if __name__ == "__main__":
    test_suurin_arvonlasku()
    test_salkku_tasapainotetaan_kuukauden_vaihteessa()
    print("Testit OK")
