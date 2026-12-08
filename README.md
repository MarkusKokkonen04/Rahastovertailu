# Rahastojen riski–tuotto-vertailu (5 v)

[In English](README_EN.md)

Vertailin viittä euromääräistä indeksirahastoa viiden vuoden ajalta. Osakerahastot
tuottivat 7–11 % vuodessa, ja maailman, USA:n ja Euroopan osakkeet olivat riskiin
suhteutettuna lähes tasaväkisiä (Sharpe 0,58–0,63). Euroalueen valtionlainat tuottivat
−2,8 % vuodessa. Kun korot nousivat vuonna 2022, lainat laskivat enemmän kuin yksikään
osakerahasto eivätkä suojanneet osakesalkkua.

*Markus Kokkonen, laskentatoimen ja rahoituksen opiskelija, Vaasan yliopisto ·
[LinkedIn](https://www.linkedin.com/in/markus-kokkonen/). Opiskeluprojekti, ei sijoitusneuvontaa.*

![100 euron sijoituksen kasvu viidessä rahastossa 26.11.2021–26.11.2026](kuvat/1_kasvu_100e.png)

Luvut perustuvat päätöskursseihin 26.11.2021–26.11.2026, ja jakso on lukittu skriptiin.
Vertailen tuottoa, riskiä, riskikorjattua tuottoa, arvonlaskuja ja korrelaatioita, ja
vuotta 2022 tarkastelen erikseen.

## Vertailtavat rahastot

| Kohde | ETF | Ticker (Xetra, EUR) |
|---|---|---|
| Maailman osakkeet | iShares Core MSCI World | EUNL.DE |
| Yhdysvaltain osakkeet | iShares Core S&P 500 | SXR8.DE |
| Euroopan osakkeet | iShares Core MSCI Europe | IQQY.DE |
| Kehittyvät markkinat | iShares Core MSCI EM IMI | IS3N.DE |
| Euroalueen valtionlainat | iShares Core € Govt Bond | EUNH.DE |
| *Riskitön korko* | Xtrackers EUR Overnight Rate Swap (€STR) | XEON.DE |

Kaikki rahastot ovat samassa pörssissä ja samassa valuutassa, joten euroissa
sijoittava näkee juuri nämä tuotot, valuuttakurssien vaikutus mukaan lukien.

## Menetelmä

- **Data:** päivän päätöskurssit Yahoo Financesta (`yfinance`, `auto_adjust=True`), eli
  osingot on sijoitettu uudelleen. Hinnat ovat rahastojen kulujen jälkeen.
- **Vuosituotto (CAGR):** (loppuarvo / alkuarvo)^(1/vuodet) − 1.
- **Volatiliteetti:** päivätuottojen keskihajonta × √252.
- **Sharpen luku:** päivittäisen ylituoton (rahaston tuotto − €STR) keskiarvo jaettuna sen
  keskihajonnalla, vuositasolle kerrottuna √252:lla. Riskittömänä korkona on toteutunut
  €STR-tuotto eikä vakio, koska korkotaso muuttui jakson aikana noin 0 %:sta yli 3 %:iin.
- **Sortino:** kuin Sharpe, mutta riskinä on vain negatiivisten ylituottojen hajonta.
- **Suurin arvonlasku:** syvin pudotus edellisestä huipusta, sekä huippu-, pohja- ja
  palautumispäivä. **Calmar** = CAGR / |suurin arvonlasku|.
- **Korrelaatiot:** viikkotuotoista (perjantaista perjantaihin), jotta päiväkohina vaikuttaa vähemmän.

## Tulokset

| Rahasto | Kokonaistuotto | CAGR | Volatiliteetti | Sharpe | Suurin lasku | Palautui |
|---|---:|---:|---:|---:|---:|---|
| USA (S&P 500) | 71,9 % | 11,4 % | 15,4 % | **0,63** | −23,3 % | 10/2025 |
| Maailma (MSCI World) | 64,9 % | 10,5 % | 14,4 % | 0,61 | −21,7 % | 10/2025 |
| Eurooppa (MSCI Europe) | 60,8 % | 10,0 % | 14,1 % | 0,58 | −19,3 % | 5/2023 |
| Kehittyvät (MSCI EM IMI) | 38,7 % | 6,8 % | 17,6 % | 0,33 | −21,3 % | 7/2024 |
| €-valtionlainat | −13,0 % | −2,8 % | 6,4 % | −0,74 | −20,9 % | ei vielä |

Jakso 26.11.2021–26.11.2026. Riskitön korko (€STR): 2,2 % vuodessa. Kaikki tunnusluvut ovat tiedostoissa
`tulokset/*.csv` ja `tulokset/tuloste.txt`.

### Vuosi 2022

| Rahasto | Tuotto 2022 | Suurin lasku 2022 |
|---|---:|---:|
| Eurooppa | −9,1 % | −19,3 % |
| Maailma | −13,6 % | −16,8 % |
| Kehittyvät | −13,8 % | −21,3 % |
| USA | −14,3 % | −17,1 % |
| €-valtionlainat | **−18,3 %** | −18,5 % |

### Kuvaajat

![Riski vs. tuotto](kuvat/2_riski_tuotto.png)
![Korrelaatiot](kuvat/3_korrelaatiot.png)
![Arvonlasku](kuvat/4_arvonlasku.png)

## Johtopäätökset

### 1. Mikä oli paras riskiin suhteutettuna?

Sharpen ja Sortinon luvun mukaan paras oli USA (S&P 500: Sharpe 0,63, Sortino 0,88),
Calmarin luvun mukaan Eurooppa (0,52, USA 0,49). Mittarit käsittelevät riskiä eri tavoin:
Sharpe mittaa päivittäistä heiluntaa, Calmar syvintä pudotusta. USA:n suurin arvonlasku
(−23,3 % keväällä 2025) oli vertailun syvin ja Euroopan (−19,3 %) matalin.

Erot (0,58–0,63) ovat kuitenkin pieniä suhteessa siihen epävarmuuteen, jolla Sharpen
luku voidaan viiden vuoden datasta arvioida, joten järjestykseen ei kannata luottaa
liikaa. Järjestys vaihtuu myös vuodesta toiseen. USA tuotti eniten vuosina 2023 ja 2024, mutta
vuonna 2025 Eurooppa tuotti 20,5 % ja USA vain 4,7 %. Selvästi muista jäivät vain
kehittyvät markkinat (Sharpe 0,33) ja valtionlainat (−0,74).

### 2. Miksi valtionlainat laskivat vuonna 2022?

Jakson alussa euroalueen valtionlainojen korot olivat lähellä nollaa, ja Saksan 10 vuoden
korko oli negatiivinen. Inflaatio kiihtyi vuonna 2022, ja EKP nosti ohjauskorkoa
heinäkuusta 2022 alkaen. Saksan 10 vuoden korko nousi −0,4 %:sta joulukuussa 2021
2,1 %:iin joulukuussa 2022 eli noin 2,5 prosenttiyksikköä. Kun korot nousevat, olemassa
olevien lainojen hinnat laskevat sitä enemmän, mitä pidempi niiden duration on. Rahaston
duration on noin 7 vuotta (6,8 vuotta lokakuussa 2026), joten
hintavaikutus on karkeasti 7 × 2,5 %-yks. ≈ −17 %. Toteutunut lasku oli −18,3 %.
Nollan tuntumassa ollut korko ei kerryttänyt korkotuloa, joka olisi pehmentänyt laskua.

Rahaston pohja tuli vasta 28.9.2023, samoihin aikoihin kun EKP lopetti koronnostonsa, ja
rahasto on yhä noin 14 % alle joulukuun 2021 huippunsa. Koko jaksolla valtionlainat
tuottivat −2,8 % vuodessa ja riskitön €STR +2,2 %. Lainat jäivät siis käteisestä noin
viisi prosenttiyksikköä vuodessa ja hävisivät sille joka vuosi paitsi 2023.

### 3. Mitä vuosi 2022 kertoo osake–korkosalkun hajautushyödystä?

Osake–korkosalkun hajautus perustuu oletukseen, että lainat nousevat, kun osakkeet
laskevat. Vuonna 2022 molemmat laskivat, ja niiden korrelaatio nousi (MSCI World ja
valtionlainat 0,23 koko jaksolla, 0,32 vuonna 2022). Kuukausittain tasapainotettu
60/40-salkku (60 % MSCI World, 40 % valtionlainat) laski vuonna 2022 −15,3 % eli enemmän
kuin pelkkä osakerahasto (−13,6 %).

Keväällä 2025 MSCI World laski 19.2.–9.4.2025 −21,7 %, mutta valtionlainat laskivat
vain −0,4 %. Lainat suojasivat siis, kun osakkeita kaatoi kasvu- tai
luottamusshokki, mutta eivät silloin, kun syynä olivat inflaatio ja nousevat korot,
koska ne painavat sekä osakkeita että lainoja. Koko jaksolla 60/40-salkun suurin
arvonlasku oli −15,8 % (osakkeilla −21,7 %) ja vuosituotto 5,2 % (osakkeilla 10,5 %).
Salkun riskiä kannattaa siksi arvioida skenaarioittain, erityisesti inflaatio- ja
korkoshokin varalta, eikä pelkän keskimääräisen korrelaation perusteella.

### 4. Kannattaako MSCI Worldin rinnalle ottaa S&P 500 -rahasto?

Hajautuksen vuoksi ei kannata. Viikkotuottojen korrelaatio on 0,98 sekä koko jaksolla
että vuonna 2022, koska MSCI Worldista noin 73 % on Yhdysvaltoja. S&P 500 -rahasto vain
kasvattaa USA:n ja sen suurimpien teknologiayhtiöiden painoa salkussa. Lisäys on
perusteltu vain, jos USA:ta halutaan tietoisesti ylipainottaa, ja silloinkin kannattaa
ensin päättää, kuinka suuri USA:n paino salkussa saa olla.

Kehittyvät markkinat, jotka eivät sisälly MSCI Worldiin, toivat tällä jaksolla enemmän
hajautusta (korrelaatio MSCI Worldiin 0,68), samoin Eurooppa (0,76). Eurooppa myös
pärjäsi USA:ta paremmin vuosina 2022 (−9,1 % ja −14,3 %) ja 2025 (20,5 % ja 4,7 %).

### 5. Mihin vertailusta on apua?

Vertailu kuvaa omaisuusluokkien ja indeksien käyttäytymistä. Siitä on apua, kun päätetään
salkun omaisuusluokista ja niiden painoista tai valitaan rahastolle vertailuindeksi.
Yksittäisen rahaston valintaan se ei riitä. Silloin pitää katsoa myös kuluja, sitä,
kuinka tarkasti rahasto seuraa indeksiään, ja miten se on pärjännyt indeksiin nähden
useilla eri jaksoilla.

*60/40-salkun luvut ovat tiedostossa `tulokset/salkku_60_40.csv` ja kevään 2025 tuotot
tiedostossa `tulokset/maailman_suurin_lasku.csv`. Skripti laskee kaikki rahastojen
tunnusluvut.*

## Lähteet

- Rahastojen hinnat: Yahoo Finance, haettu `yfinance`-kirjastolla
- Saksan 10 vuoden korko (kuukausikeskiarvot): OECD, FRED-sarja
  [IRLTLT01DEM156N](https://fred.stlouisfed.org/series/IRLTLT01DEM156N)
- EKP:n ensimmäinen koronnosto
  [21.7.2022](https://www.ecb.europa.eu/press/pr/date/2022/html/ecb.mp220721~53e5bdd317.en.html)
  ja viimeinen
  [14.9.2023](https://www.ecb.europa.eu/press/pr/date/2023/html/ecb.mp230914~aab39f8c21.en.html)
- Lainarahaston duration (6,8 vuotta): iShares Core € Govt Bond UCITS ETF,
  [rahastoesite lokakuu 2026](https://www.ishares.com/gls-download/literature/fact-sheet/iega-ishares-core-govt-bond-ucits-etf-fund-fact-sheet-en-gb.pdf)
- Yhdysvaltojen paino MSCI Worldissa (72,85 %):
  [MSCI World Index -esite](https://www.msci.com/documents/10199/255599/msci-world-index.pdf)

## Rajoitukset

- Viisi vuotta on yksi markkinasykli, ja alkupäivä osuu lähelle korkojen pohjaa.
  Tämä rankaisee lainarahastoa poikkeuksellisen paljon. Eri alku- tai loppupäivä voi
  muuttaa järjestystä.
- Sharpen luku olettaa, että volatiliteetti kuvaa riskiä hyvin. Se ei huomioi
  laskujen syvyyttä eikä tuottojakauman vinoutta (siksi mukana ovat myös Sortino ja Calmar).
- Historiallinen tuotto ei ennusta tulevaa.

## Ajaminen

Tarvitset Python 3.11:n tai uudemman.

Windows (PowerShell tai komentokehote):

```bash
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python analyysi.py
```

macOS (Pääte):

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python analyysi.py
```

Ensimmäinen ajo hakee hinnat jaksolta 26.11.2021–26.11.2026 Yahoo Financesta ja tallentaa
ne tiedostoon `data/hinnat_2021-11-26_2026-11-26.csv`, jota ei ole versioitu. Seuraavat ajot
käyttävät tätä tiedostoa, joten luvut pysyvät samoina. Yahoo korjaa joskus historiallista
dataa jälkikäteen. Jos haluat uusimman datan, poista tiedosto ja aja skripti uudelleen;
luvut voivat silloin muuttua kaukaisissa desimaaleissa. Jakson voi vaihtaa vakiolla
`LOPPUPAIVA` tiedostossa `analyysi.py`. Jakson pitää alkaa ennen vuotta 2022, koska
vuotta 2022 tarkastellaan erikseen.

Testit: `.venv\Scripts\python test_analyysi.py` (macOS: `.venv/bin/python test_analyysi.py`).
