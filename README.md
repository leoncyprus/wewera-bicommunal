# Wewera Bicommunal

Daily life in Cyprus, north and south side by side, in Turkish, English and Greek.
An open-source companion to [wewera.com](https://wewera.com).

**TR:** Kıbrıs'ın iki tarafından hava, etkinlik, kapı ve fiyat bilgisini yan yana gösterir. Herkese eşit açıktır.
**EL:** Καιρός, εκδηλώσεις, οδοφράγματα και τιμές από τις δύο πλευρές της Κύπρου, μαζί. Ανοικτό σε όλους εξίσου.

As far as we know, this is the first open-source project in Cyprus that brings everyday services from both communities together with a search assistant. If you know an earlier one, tell us and we will link to it.

## Related projects

- [Cypcomp](https://github.com/43134gc4b4y-star/Cypcomp) compares supermarket prices north and south. Its daily GitHub Actions flow inspired ours. No code was copied.
- [cyprus-solution-landscape-ai](https://github.com/Cpsaltis-max/cyprus-solution-landscape-ai) presents bicommunal survey data.

## How it works

Every morning GitHub Actions runs the tests, collects the data, builds the site and publishes it on GitHub Pages.

| Folder | What is in it |
| --- | --- |
| `config/sources.yaml` | Sources, with the same number of places from each side |
| `config/matching.yaml` | Which northern price sits next to which southern price |
| `config/transport.yaml`, `borders.yaml`, `bicommunal.yaml` | Fares, the nine crossings, Technical Committee events. Entered by hand |
| `mcp_servers/`, `.claude/skills/` | Tools and instructions for Claude Code |
| `scraper/` | Collects the data |
| `data/` | The latest data as JSON. Every record has `source_url` and `updated_at` |
| `site/` | The website and `build.py`, which makes its pages |

If a source fails, yesterday's data stays and its age is recorded in `data/status.json`.

## What it does not do

- Prices are checked by hand, not every day. The date is on the page.
- Crossing times come from people and are shown only after a check. There is no official live feed.
- The search shows records from the guide. It does not generate text, book or take payments. Bookings go to WhatsApp, and you send the message yourself.

## Run it yourself

```
pip install -r requirements.txt pytest
python -m pytest tests
python scraper/run.py && python site/build.py
```

Code: MIT. Places: © OpenStreetMap contributors, ODbL. Weather: Open-Meteo, CC BY 4.0. Rates: European Central Bank.
