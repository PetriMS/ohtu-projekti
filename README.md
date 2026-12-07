# Ohtu-projekti

Ohjelmistotuotanto-kurssin miniprojekti, ryhmä 6

[![CI](https://github.com/xNPx3/ohtu-projekti/actions/workflows/main.yml/badge.svg)](https://github.com/xNPx3/ohtu-projekti/actions/workflows/main.yml)
[![codecov](https://codecov.io/gh/xNPx3/ohtu-projekti/graph/badge.svg?token=L3MEWVPAWT)](https://codecov.io/gh/xNPx3/ohtu-projekti)

## Raportti
[Linkki](https://docs.google.com/document/d/1k_KeQrrEp2cJIk9u6T15kFi8-6t3KH_nMXC7qcdnBaA/edit?usp=sharing)

## Definition of Done
![Dofinition of Done kuva](UI_kuvat/DoD.png)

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

## Database

Create the SQLite database and add example references with:

```bash
uv run init_database
```

![Database_kuva](UI_kuvat/Database_parempi.png)
