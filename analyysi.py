"""
Rahastojen riski–tuotto-vertailu: viisi euromääräistä UCITS-ETF:ää viiden vuoden ajalta
(26.11.2021–26.11.2026, jakso lukittu vakioilla ALKUPAIVA ja LOPPUPAIVA).

Ajo:   .venv\\Scripts\\python analyysi.py
Tulos: data/hinnat_<alku>_<loppu>.csv, tulokset/*.csv, tulokset/tuloste.txt, kuvat/*.png (suomeksi)
       ja kuvat/en/*.png (englanniksi)

Kaikki rahastot on listattu Xetrassa euroissa, joten valuutta ja kaupankäyntipäivät
ovat samat. Hinnat ovat osinko-oikaistuja (auto_adjust=True), eli jakavien rahastojen
osingot on sijoitettu laskennallisesti uudelleen. Rahastojen kulut (TER) näkyvät jo
hinnoissa, joten tuotot ovat kulujen jälkeisiä.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import seaborn as sns
import yfinance as yf
from matplotlib.transforms import Bbox

# --- Asetukset -----------------------------------------------------------------

RAHASTOT = {
    "EUNL.DE": "Maailma (MSCI World)",
    "SXR8.DE": "USA (S&P 500)",
    "IQQY.DE": "Eurooppa (MSCI Europe)",
    "IS3N.DE": "Kehittyvät (MSCI EM IMI)",
    "EUNH.DE": "€-valtionlainat",
}
RISKITON = "XEON.DE"  # Xtrackers EUR Overnight Rate Swap: seuraa €STR-korkoa
# Osake–korkosalkku: 60 % MSCI World, 40 % valtionlainat, tasapainotus kuukausittain.
SALKKU = {"EUNL.DE": 0.6, "EUNH.DE": 0.4}
VUOSIA = 5
# Jakso on lukittu, jotta README:n luvut ja johtopäätökset pysyvät voimassa uusissakin ajoissa.
LOPPUPAIVA = pd.Timestamp("2026-11-26")
ALKUPAIVA = LOPPUPAIVA - pd.DateOffset(years=VUOSIA)
KAUPPAPAIVIA = 252

JUURI = Path(__file__).parent
DATA, TULOKSET, KUVAT = JUURI / "data", JUURI / "tulokset", JUURI / "kuvat"

# Kuvaajien tekstit kielittäin. Suomenkieliset kuvat tallennetaan kansioon kuvat/,
# englanninkieliset kansioon kuvat/en/ (README_EN.md).
KIELET = {
    "fi": {
        "kansio": KUVAT,
        "rahastot": RAHASTOT,
        "pvm": "%d.%m.%Y",
        "desimaali": ",",
        "pros": "\u00a0%",  # suomessa välilyönti ennen %-merkkiä
        "korot_2022": "2022: korot nousevat",
        "kasvu_otsikko": "100 euron sijoituksen kasvu",
        "kasvu_y": "Arvo (€, osingot uudelleensijoitettu)",
        "loppuarvo": "{nimi}  {arvo:.0f} €",
        "paras_suora": "Paras Sharpe-suora:\n{nimi}",
        "riskiton": "Riskitön €STR {rf}",
        "riski_x": "Riski: volatiliteetti (vuositasolla)",
        "riski_y": "Tuotto: vuosituotto (CAGR)",
        "riski_otsikko": "Riski vs. tuotto {a}–{l}",
        "korr_otsikko": "Korrelaatiot, viikkotuotot – {jakso}",
        "koko_jakso": "koko jakso",
        "vuosi_2022": "vuosi 2022",
        "arvonlasku_otsikko": "Arvonlasku edellisestä huipusta (drawdown)",
    },
    "en": {
        "kansio": KUVAT / "en",
        "rahastot": {
            "EUNL.DE": "World (MSCI World)",
            "SXR8.DE": "US (S&P 500)",
            "IQQY.DE": "Europe (MSCI Europe)",
            "IS3N.DE": "Emerging (MSCI EM IMI)",
            "EUNH.DE": "€ government bonds",
        },
        "pvm": "%d %b %Y",
        "desimaali": ".",
        "pros": "%",
        "korot_2022": "2022: rates rising",
        "kasvu_otsikko": "Growth of a €100 investment",
        "kasvu_y": "Value (€, dividends reinvested)",
        "loppuarvo": "{nimi}  €{arvo:.0f}",
        "paras_suora": "Best Sharpe line:\n{nimi}",
        "riskiton": "Risk-free €STR {rf}",
        "riski_x": "Risk: volatility (annualised)",
        "riski_y": "Return: annual return (CAGR)",
        "riski_otsikko": "Risk vs. return {a} – {l}",
        "korr_otsikko": "Correlations of weekly returns – {jakso}",
        "koko_jakso": "full period",
        "vuosi_2022": "2022",
        "arvonlasku_otsikko": "Decline from previous peak (drawdown)",
    },
}

# Värit kiinteässä järjestyksessä (sama rahasto = sama väri kaikissa kuvissa).
VARIT = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"]
PINTA, TEKSTI, TEKSTI2, RUUDUKKO = "#fcfcfb", "#0b0b0b", "#52514e", "#e6e5e0"


# --- 1. Datan haku -------------------------------------------------------------

def hae_hinnat() -> pd.DataFrame:
    """Hinnat tallennetusta tiedostosta, jos sellainen on tälle jaksolle; muuten Yahoosta.
    Uusi haku Yahoosta: poista tiedosto. Jakso on nimessä, ettei vaihdettu jakso lue vanhaa dataa."""
    tickerit = list(RAHASTOT) + [RISKITON]
    tiedosto = DATA / f"hinnat_{ALKUPAIVA:%Y-%m-%d}_{LOPPUPAIVA:%Y-%m-%d}.csv"
    if tiedosto.exists():
        hinnat = pd.read_csv(tiedosto, index_col=0, parse_dates=True)
        if list(hinnat.columns) == tickerit:
            return hinnat
    # yfinancen end-päivä ei sisälly tulokseen, joten haetaan päivää pidemmälle.
    raaka = yf.download(tickerit, start=ALKUPAIVA, end=LOPPUPAIVA + pd.Timedelta(days=1),
                        auto_adjust=True, progress=False)
    hinnat = raaka["Close"][tickerit].dropna(how="all")
    puuttuvat = hinnat.columns[hinnat.isna().all()].tolist()
    if puuttuvat:
        raise RuntimeError(f"Yahoo Finance ei palauttanut hintoja: {', '.join(puuttuvat)}")
    hinnat = hinnat.loc[ALKUPAIVA:LOPPUPAIVA].ffill().dropna()
    if hinnat.index[-1] < LOPPUPAIVA:
        # Vajaata dataa ei tallenneta, jotta seuraava ajo hakee puuttuvat päivät.
        print(f"Varoitus: data päättyy {hinnat.index[-1]:%d.%m.%Y}, ei {LOPPUPAIVA:%d.%m.%Y}. "
              "Dataa ei tallennettu.")
    else:
        DATA.mkdir(exist_ok=True)
        hinnat.to_csv(tiedosto)
    return hinnat


# --- 2. Tunnusluvut ------------------------------------------------------------

def suurin_arvonlasku(hinta: pd.Series) -> tuple[float, pd.Timestamp, pd.Timestamp, pd.Timestamp | None]:
    huippu = hinta.cummax()
    lasku = hinta / huippu - 1
    pohja = lasku.idxmin()
    huippupaiva = hinta.loc[:pohja].idxmax()
    palautuminen = hinta.loc[pohja:][hinta.loc[pohja:] >= hinta.loc[huippupaiva]]
    return lasku.min(), huippupaiva, pohja, (palautuminen.index[0] if len(palautuminen) else None)


def laske_tunnusluvut(hinnat: pd.DataFrame) -> pd.DataFrame:
    tuotot = hinnat.pct_change().dropna()
    vuodet = (hinnat.index[-1] - hinnat.index[0]).days / 365.25
    rf_paiva = tuotot[RISKITON]
    rf_vuosi = (hinnat[RISKITON].iloc[-1] / hinnat[RISKITON].iloc[0]) ** (1 / vuodet) - 1

    rivit = []
    for t, nimi in RAHASTOT.items():
        p, r = hinnat[t], tuotot[t]
        cagr = (p.iloc[-1] / p.iloc[0]) ** (1 / vuodet) - 1
        vol = r.std() * np.sqrt(KAUPPAPAIVIA)
        ylituotto = r - rf_paiva
        sharpe = ylituotto.mean() / ylituotto.std() * np.sqrt(KAUPPAPAIVIA)
        alas = ylituotto[ylituotto < 0]
        sortino = ylituotto.mean() * KAUPPAPAIVIA / (np.sqrt((alas**2).sum() / len(ylituotto)) * np.sqrt(KAUPPAPAIVIA))
        mdd, huippu, pohja, palautui = suurin_arvonlasku(p)
        rivit.append({
            "Rahasto": nimi,
            "Ticker": t,
            "Kokonaistuotto": p.iloc[-1] / p.iloc[0] - 1,
            "Vuosituotto (CAGR)": cagr,
            "Volatiliteetti": vol,
            "Sharpe": sharpe,
            "Sortino": sortino,
            "Suurin arvonlasku": mdd,
            "Huippu": huippu.date(),
            "Pohja": pohja.date(),
            "Palautui": palautui.date() if palautui is not None else "ei vielä",
            "Calmar": cagr / abs(mdd),
        })
    df = pd.DataFrame(rivit).set_index("Rahasto")
    df.attrs["rf_vuosi"] = rf_vuosi
    df.attrs["jakso"] = (hinnat.index[0].date(), hinnat.index[-1].date())
    return df


def vuosituotot(hinnat: pd.DataFrame) -> pd.DataFrame:
    """Kalenterivuosien tuotot (ensimmäinen ja viimeinen vuosi ovat osittaisia)."""
    vuoden_loppu = hinnat.groupby(hinnat.index.year).last()
    lahto = hinnat.iloc[[0]].set_index(pd.Index([vuoden_loppu.index[0] - 1]))
    vt = pd.concat([lahto, vuoden_loppu]).pct_change().dropna()
    vt = vt[list(RAHASTOT) + [RISKITON]].rename(columns={**RAHASTOT, RISKITON: "Riskitön (€STR)"})
    vt.index = [f"{v} (osa)" if v in (hinnat.index[0].year, hinnat.index[-1].year) else str(v)
                for v in vt.index]
    vt.index.name, vt.columns.name = "Vuosi", None
    return vt


def alku_2022(hinnat: pd.DataFrame) -> pd.Timestamp:
    """Vuoden 2021 viimeinen kaupankäyntipäivä = vuoden 2022 lähtötaso."""
    return hinnat.loc[:"2021-12-31"].index[-1]


def vuosi_2022(hinnat: pd.DataFrame) -> pd.DataFrame:
    jakso = hinnat.loc[alku_2022(hinnat):"2022-12-31"]
    rivit = {}
    for t, nimi in RAHASTOT.items():
        p = jakso[t]
        rivit[nimi] = {
            "Tuotto 2022": p.iloc[-1] / p.iloc[0] - 1,
            "Suurin lasku 2022": (p / p.cummax() - 1).min(),
            "Volatiliteetti 2022": p.pct_change().std() * np.sqrt(KAUPPAPAIVIA),
        }
    return pd.DataFrame(rivit).T


def korrelaatiot(hinnat: pd.DataFrame, alku=None, loppu=None) -> pd.DataFrame:
    # Viikkotuotot (perjantaista perjantaihin) vähentävät päiväkohinaa.
    viikko = hinnat[list(RAHASTOT)].loc[alku:loppu].resample("W-FRI").last().pct_change().dropna()
    kk = viikko.rename(columns=RAHASTOT).corr()
    kk.index.name = kk.columns.name = None
    return kk


def salkun_arvo(hinnat: pd.DataFrame) -> pd.Series:
    """Osake–korkosalkun arvo (alussa 1). Painot palautetaan tavoitteeseen kuukauden
    vaihteessa, eli ennen kunkin kuukauden ensimmäisen kaupankäyntipäivän tuottoa."""
    painot = np.array(list(SALKKU.values()))
    tuotot = hinnat[list(SALKKU)].pct_change().iloc[1:]
    osat, arvot, kuukausi = painot.copy(), [1.0], None
    for paiva, r in zip(tuotot.index, tuotot.to_numpy()):
        if kuukausi is not None and paiva.month != kuukausi:
            osat = painot * osat.sum()
        kuukausi = paiva.month
        osat = osat * (1 + r)
        arvot.append(osat.sum())
    return pd.Series(arvot, index=hinnat.index)


def salkku_vertailu(hinnat: pd.DataFrame) -> pd.DataFrame:
    """60/40-salkku verrattuna sen osiin: koko jakson tunnusluvut ja vuoden 2022 tuotto."""
    vuodet = (hinnat.index[-1] - hinnat.index[0]).days / 365.25
    sarjat = {"60/40-salkku": salkun_arvo(hinnat)} | {RAHASTOT[t]: hinnat[t] for t in SALKKU}
    rivit = {}
    for nimi, p in sarjat.items():
        v22 = p.loc[alku_2022(hinnat):"2022-12-31"]
        rivit[nimi] = {
            "Vuosituotto (CAGR)": (p.iloc[-1] / p.iloc[0]) ** (1 / vuodet) - 1,
            "Volatiliteetti": p.pct_change().std() * np.sqrt(KAUPPAPAIVIA),
            "Suurin arvonlasku": suurin_arvonlasku(p)[0],
            "Tuotto 2022": v22.iloc[-1] / v22.iloc[0] - 1,
        }
    return pd.DataFrame(rivit).T


def tuotot_maailman_laskussa(hinnat: pd.DataFrame, tl: pd.DataFrame) -> pd.DataFrame:
    """Rahastojen tuotot MSCI Worldin suurimman arvonlaskun aikana (huipusta pohjaan)."""
    rivi = tl.loc[RAHASTOT["EUNL.DE"]]
    huippu, pohja = pd.Timestamp(rivi["Huippu"]), pd.Timestamp(rivi["Pohja"])
    tuotto = hinnat.loc[pohja, list(RAHASTOT)] / hinnat.loc[huippu, list(RAHASTOT)] - 1
    tuotto = tuotto.rename(index=RAHASTOT).rename_axis(None)
    return tuotto.to_frame(f"Tuotto {huippu:%d.%m.%Y}–{pohja:%d.%m.%Y}")


# --- 3. Kuvaajat ---------------------------------------------------------------

def luku(x: float, k: dict, des: int = 2) -> str:
    """Luku kuvan kielen desimaalimerkillä ja oikealla miinusmerkillä; -0,00 näkyy nollana."""
    return f"{round(x, des) + 0.0:.{des}f}".replace("-", "−").replace(".", k["desimaali"])


def tyyli():
    sns.set_theme(style="white", rc={
        "figure.facecolor": PINTA, "axes.facecolor": PINTA, "savefig.facecolor": PINTA,
        "axes.edgecolor": RUUDUKKO, "axes.labelcolor": TEKSTI2, "text.color": TEKSTI,
        "xtick.color": TEKSTI2, "ytick.color": TEKSTI2, "axes.grid": True, "axes.grid.axis": "y",
        "grid.color": RUUDUKKO, "grid.linewidth": 0.8, "font.size": 10,
        "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 14,
        "axes.titleweight": "normal", "axes.titlelocation": "left",
    })


def kuva_kasvu(hinnat: pd.DataFrame, k: dict):
    nimet = k["rahastot"]
    sata = hinnat[list(RAHASTOT)] / hinnat[list(RAHASTOT)].iloc[0] * 100
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.axvspan(pd.Timestamp("2022-01-01"), pd.Timestamp("2022-12-31"), color="#f0efec", zorder=0)
    ax.text(pd.Timestamp("2022-07-01"), 0.98, k["korot_2022"], transform=ax.get_xaxis_transform(),
            ha="center", va="top", color=TEKSTI2, fontsize=9)
    ax.axhline(100, color=TEKSTI2, linewidth=0.8, linestyle=(0, (3, 3)))
    loput = []
    for t, vari in zip(RAHASTOT, VARIT):
        ax.plot(sata.index, sata[t], color=vari, linewidth=2, label=nimet[t])
        loput.append([sata[t].iloc[-1], t, vari])
    # Suorat nimikkeet viivojen päähän; työnnetään erilleen jos ovat päällekkäin.
    loput.sort()
    vali = (sata.max().max() - sata.min().min()) * 0.045
    for i in range(1, len(loput)):
        loput[i][0] = max(loput[i][0], loput[i - 1][0] + vali)
    for y, t, vari in loput:
        arvo = sata[t].iloc[-1]
        # Selitettä ei ole: viivan värinen yhdysviiva vie pisteestä nimeen.
        ax.annotate(k["loppuarvo"].format(nimi=nimet[t], arvo=arvo), xy=(sata.index[-1], arvo),
                    xytext=(1.02, y), textcoords=ax.get_yaxis_transform(), va="center",
                    color=TEKSTI, fontsize=9, annotation_clip=False,
                    arrowprops=dict(arrowstyle="-", color=vari, linewidth=1, shrinkA=2, shrinkB=0))
        ax.plot([sata.index[-1]], [arvo], marker="o", markersize=5, color=vari, clip_on=False)
    ax.set_title(k["kasvu_otsikko"])
    ax.set_xlabel("")
    ax.set_ylabel(k["kasvu_y"])
    ax.set_xlim(sata.index[0], sata.index[-1])
    fig.subplots_adjust(right=0.76, bottom=0.08, top=0.92)
    fig.savefig(k["kansio"] / "1_kasvu_100e.png", dpi=150)
    plt.close(fig)


def kuva_riski_tuotto(tl: pd.DataFrame, k: dict):
    # Rivit nimetään kuvan kielellä; attrs (riskitön korko, jakso) säilyy rename-kutsussa.
    tl = tl.rename(index=dict(zip(tl.index, tl["Ticker"].map(k["rahastot"]))))
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.grid(True, axis="both")
    rf = tl.attrs["rf_vuosi"]
    # Pääomamarkkinasuora: riskitön korko + paras Sharpe -> näyttää riskikorjatun "rajan".
    paras = tl["Sharpe"].idxmax()
    xmax = tl["Volatiliteetti"].max() * 1.15
    kulma = (tl.loc[paras, "Vuosituotto (CAGR)"] - rf) / tl.loc[paras, "Volatiliteetti"]
    ax.plot([0, xmax], [rf, rf + kulma * xmax], color=TEKSTI2, linewidth=1, linestyle=(0, (4, 3)))
    ax.text(xmax * 0.98, rf + kulma * xmax * 0.98, k["paras_suora"].format(nimi=paras), ha="right",
            va="bottom", color=TEKSTI2, fontsize=8)
    ax.scatter([0], [rf], s=60, color=TEKSTI2, edgecolor=PINTA, linewidth=2, zorder=3)
    ax.annotate(k["riskiton"].format(rf=luku(rf * 100, k, 1) + k["pros"]), (0, rf),
                xytext=(8, -12), textcoords="offset points",
                fontsize=9, color=TEKSTI2)
    koko = 140
    for (_, rivi), vari in zip(tl.iterrows(), VARIT):
        ax.scatter(rivi["Volatiliteetti"], rivi["Vuosituotto (CAGR)"], s=koko, color=vari,
                   edgecolor=PINTA, linewidth=2, zorder=4)
    for akseli in (ax.xaxis, ax.yaxis):
        akseli.set_major_locator(mtick.MultipleLocator(0.02))
        akseli.set_major_formatter(mtick.PercentFormatter(1, decimals=0, symbol=k["pros"]))
    ax.set_xlim(0, xmax)
    ax.set_xlabel(k["riski_x"])
    ax.set_ylabel(k["riski_y"])
    a, l = tl.attrs["jakso"]
    ax.set_title(k["riski_otsikko"].format(a=a.strftime(k["pvm"]), l=l.strftime(k["pvm"])))
    fig.tight_layout()
    ax.set_ylim(ax.get_ylim())  # lukitaan akselit ennen nimikkeiden mittaamista
    sijoita_nimikkeet(fig, ax, tl, koko, k)
    fig.savefig(k["kansio"] / "2_riski_tuotto.png", dpi=150)
    plt.close(fig)


def _paallekkain(a, b) -> float:
    """Kahden pikselilaatikon päällekkäisen alueen pinta-ala."""
    return max(0, min(a.x1, b.x1) - max(a.x0, b.x0)) * max(0, min(a.y1, b.y1) - max(a.y0, b.y0))


def sijoita_nimikkeet(fig, ax, tl: pd.DataFrame, koko: float, k: dict):
    """Riski–tuotto-kuvan nimikkeet: kokeillaan kahdeksaa paikkaa pisteen ympärillä ja valitaan
    se, joka peittää vähiten muita pisteitä, jo sijoitettuja nimikkeitä ja kuvan reunoja.
    Muiden rahastojen pisteiden ympärillä on lisäväli, ettei nimike näytä kuuluvan väärälle
    pisteelle. Data vaihtuu, kun jakso tai hinnat päivitetään, joten kiinteät säännöt eivät riitä."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    alue = fig.bbox
    sade = np.sqrt(koko) / 2 * fig.dpi / 72 + 2
    xy = ax.transData.transform(tl[["Volatiliteetti", "Vuosituotto (CAGR)"]].to_numpy())

    def laatikko(x, y, r):
        return Bbox.from_extents(x - r, y - r, x + r, y + r)

    tekstit = [t.get_window_extent(renderer) for t in ax.texts]  # €STR- ja suoran tekstit
    nimikkeet = []
    ehdokkaat = [(10, 0, "left", "center"), (-10, 0, "right", "center"),
                 (8, 8, "left", "bottom"), (8, -8, "left", "top"),
                 (-8, 8, "right", "bottom"), (-8, -8, "right", "top"),
                 (0, 12, "center", "bottom"), (0, -12, "center", "top")]
    for i, ((nimi, rivi), (x, y)) in enumerate(zip(tl.iterrows(), xy)):
        esteet = [laatikko(px, py, sade if j == i else 2.5 * sade) for j, (px, py) in enumerate(xy)]
        esteet += tekstit + nimikkeet
        paras, paras_hinta = None, np.inf
        for dx, dy, ha, va in ehdokkaat:
            ann = ax.annotate(f"{nimi}\nSharpe {luku(rivi['Sharpe'], k)}",
                              (rivi["Volatiliteetti"], rivi["Vuosituotto (CAGR)"]),
                              xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                              fontsize=9, color=TEKSTI, zorder=5,
                              bbox=dict(boxstyle="square,pad=0.15", facecolor=PINTA,
                                        edgecolor="none", alpha=0.85))
            bb = ann.get_window_extent(renderer)
            hinta = sum(_paallekkain(bb, e) for e in esteet) \
                + (bb.width * bb.height - _paallekkain(bb, alue)) * 10
            if hinta < paras_hinta:
                if paras is not None:
                    paras.remove()
                paras, paras_hinta, paras_bb = ann, hinta, bb
            else:
                ann.remove()
        nimikkeet.append(paras_bb)


def kuva_korrelaatio(koko: pd.DataFrame, v2022: pd.DataFrame, k: dict):
    cmap = sns.blend_palette(["#2a78d6", "#f0efec", "#e34948"], as_cmap=True)  # sininen–harmaa–punainen
    nimeksi = {RAHASTOT[t]: k["rahastot"][t] for t in RAHASTOT}
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    for ax, kk, otsikko in [(axes[0], koko, k["koko_jakso"]), (axes[1], v2022, k["vuosi_2022"])]:
        kk = kk.rename(index=nimeksi, columns=nimeksi)
        # Diagonaali (aina 1,00) jätetään pois, jolloin ensimmäinen rivi ja viimeinen sarake tyhjenevät.
        kk = kk.iloc[1:, :-1]
        maski = np.triu(np.ones_like(kk, dtype=bool), k=1)
        sns.heatmap(kk, mask=maski, annot=kk.map(lambda x: luku(x, k)), fmt="",
                    cmap=cmap, vmin=-1, vmax=1, center=0,
                    square=True, linewidths=2, linecolor=PINTA, cbar=False, ax=ax,
                    annot_kws={"color": TEKSTI, "fontsize": 10})
        ax.set_title(k["korr_otsikko"].format(jakso=otsikko))
        ax.tick_params(axis="x", rotation=30)
        ax.grid(False)
        plt.setp(ax.get_xticklabels(), ha="right")
    fig.tight_layout()
    fig.savefig(k["kansio"] / "3_korrelaatiot.png", dpi=150)
    plt.close(fig)


def kuva_arvonlasku(hinnat: pd.DataFrame, k: dict):
    """Kuinka syvällä edellisestä huipusta kukin rahasto on ollut."""
    fig, ax = plt.subplots(figsize=(11, 4.5))
    for t, vari in zip(RAHASTOT, VARIT):
        p = hinnat[t]
        ax.plot(p.index, p / p.cummax() - 1, color=vari, linewidth=2, label=k["rahastot"][t])
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(1, decimals=0, symbol=k["pros"]))
    ax.set_title(k["arvonlasku_otsikko"])
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=5, frameon=False, fontsize=9)
    ax.set_xlim(hinnat.index[0], hinnat.index[-1])
    fig.tight_layout()
    fig.savefig(k["kansio"] / "4_arvonlasku.png", dpi=150)
    plt.close(fig)


# --- Ajo -----------------------------------------------------------------------

def main():
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    if ALKUPAIVA >= pd.Timestamp("2021-12-31"):
        raise SystemExit(f"Jakso alkaa {ALKUPAIVA:%d.%m.%Y}, mutta sen pitää alkaa ennen "
                         "31.12.2021, koska vuosi 2022 analysoidaan erikseen. Valitse LOPPUPAIVA "
                         "viimeistään 30.12.2026.")
    TULOKSET.mkdir(exist_ok=True)
    for k in KIELET.values():
        k["kansio"].mkdir(parents=True, exist_ok=True)
    hinnat = hae_hinnat()

    tl = laske_tunnusluvut(hinnat)
    vt = vuosituotot(hinnat)
    v22 = vuosi_2022(hinnat)
    kk_koko = korrelaatiot(hinnat)
    kk_2022 = korrelaatiot(hinnat, alku_2022(hinnat), "2022-12-31")
    salkku = salkku_vertailu(hinnat)
    lasku = tuotot_maailman_laskussa(hinnat, tl)

    tl.to_csv(TULOKSET / "tunnusluvut.csv")
    vt.to_csv(TULOKSET / "vuosituotot.csv")
    v22.to_csv(TULOKSET / "vuosi_2022.csv")
    kk_koko.to_csv(TULOKSET / "korrelaatiot.csv")
    kk_2022.to_csv(TULOKSET / "korrelaatiot_2022.csv")
    salkku.to_csv(TULOKSET / "salkku_60_40.csv")
    lasku.to_csv(TULOKSET / "maailman_suurin_lasku.csv")

    tyyli()
    for k in KIELET.values():
        kuva_kasvu(hinnat, k)
        kuva_riski_tuotto(tl, k)
        kuva_korrelaatio(kk_koko, kk_2022, k)
        kuva_arvonlasku(hinnat, k)

    pd.set_option("display.width", 200)
    a, l = tl.attrs["jakso"]
    pros = ["Kokonaistuotto", "Vuosituotto (CAGR)", "Volatiliteetti", "Suurin arvonlasku"]
    nayta = tl.copy()
    for c in pros:
        nayta[c] = nayta[c].map("{:.1%}".format)
    for c in ["Sharpe", "Sortino", "Calmar"]:
        nayta[c] = nayta[c].map("{:.2f}".format)
    osat = [
        f"Jakso {a} – {l}, riskitön korko (€STR) {tl.attrs['rf_vuosi']:.2%}/v\n",
        nayta.drop(columns="Ticker").to_string(),
        "Kalenterivuosien tuotot:\n" + vt.map("{:.1%}".format).to_string(),
        "Vuosi 2022:\n" + v22.map("{:.1%}".format).to_string(),
        "Korrelaatiot (koko jakso):\n" + kk_koko.round(2).to_string(),
        "Korrelaatiot (2022):\n" + kk_2022.round(2).to_string(),
        "60/40-salkku (60 % MSCI World, 40 % valtionlainat, tasapainotus kuukausittain):\n"
        + salkku.map("{:.1%}".format).to_string(),
        "Tuotot MSCI Worldin suurimman arvonlaskun aikana:\n" + lasku.map("{:.1%}".format).to_string(),
    ]
    teksti = osat[0] + "\n" + " \n\n".join(osat[1:]) + "\n"
    print(teksti, end="")
    (TULOKSET / "tuloste.txt").write_text(teksti, encoding="utf-8")


if __name__ == "__main__":
    main()
