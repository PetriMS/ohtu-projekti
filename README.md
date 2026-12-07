# Ohtu-projekti

Ohjelmistotuotanto-kurssin miniprojekti, ryhmä 6

[![CI](https://github.com/xNPx3/ohtu-projekti/actions/workflows/main.yml/badge.svg)](https://github.com/xNPx3/ohtu-projekti/actions/workflows/main.yml)

Unit-test coverage (`src/modules`): **100%** [HTML report from the latest CI run](https://github.com/xNPx3/ohtu-projekti/actions/workflows/main.yml?query=branch%3Amain)

## Raportti
[Linkki](https://docs.google.com/document/d/1k_KeQrrEp2cJIk9u6T15kFi8-6t3KH_nMXC7qcdnBaA/edit?usp=sharing)

## Sovelluksen käyttö

![UI_kuva](UI_kuvat/UI_tavoite.png)

Sovelluksen näkymä on jaettu kolmeen osaan:

**Työkalupalkki (ylhäällä)** sisältää painikkeet lähteen lisäämiseen (Add),
muokkaamiseen (Edit), poistamiseen (Delete) ja valinnan poistamiseen (Uncheck)
sekä hakukentän, jolla lähdelistaa voi suodattaa.

**Lomake (vasemmalla)** sisältää lähteen tietokentät: kirjoittaja, otsikko,
julkaisija, osoite, vuosi, tägit ja viiteavain (ID). Lomakkeella lisätään uusia
lähteitä ja muokataan olemassa olevia.

**Lähdelista (oikealla)** näyttää kaikki tallennetut lähteet selattavana listana.
Kun käyttäjä klikkaa lähdettä, sen tiedot avautuvat vasemmalle lomakkeelle,
jolloin lähdettä voi muokata tai sen voi poistaa. Uncheck-painike poistaa
valinnan ja tyhjentää lomakkeen uutta lähdettä varten.

## Asennus

Vaatimukset: [uv](https://docs.astral.sh/uv/) 0.13.7 tai uudempi.

1. Kloonaa repositorio:

   ```bash
   git clone <repositorion-osoite>
   cd ohtu-projekti
   ```

2. Asenna riippuvuudet:

   ```bash
   uv sync
   ```

## Käynnistys

```bash
uv run ohtu
```

## Definition of Done
![Dofinition of Done kuva](UI_kuvat/DoD.png)

## Database

Create the SQLite database and add example references with:

```bash
uv run init_database
```

![Database_kuva](UI_kuvat/Database_parempi.png)
