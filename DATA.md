# Krishna Mukh data files

All times are Indian time (IST, UTC+5:30). `j` is the Julian day in UT, so `(j - 2440587.5) * 86400000` is the Unix time in milliseconds. `d` is the IST date (`YYYY-MM-DD`) and `h` the IST time (`HH:MM`, rounded to the minute). Longitudes are degrees 0–360: `lt` tropical, `ls` sidereal (Lahiri ayanamsa, true, with nutation). Rahu and Ketu are the mean node. Made with Swiss Ephemeris 2.10.

## Which file covers what

| File | Range | What |
|---|---|---|
| `past.json` | 1 Jan 2007 – 12 Nov 2023 | every event, plus `orb`, `nak`, `sap` for those years |
| `index.html` (`d-data` block) | 12 Nov 2023 – 12 Nov 2029 | every event; `meta`, daily `pos` and `orb` (perigee/apogee from 2023, planets' perihelion/aphelion) |
| `future.json` | 13 Nov 2029 – 31 Dec 2040 | every event, daily `pos` |
| `home.json` | 12 Nov 2023 – 2040 | `nak` and `sap` |
| `archive.json` | 1500 – 2100 | slow planets and eclipses only (the page ignores its 2007–2023 part, which `past.json` covers) |
| `rare.json` | 1959 – 2100 | the Rare tab's list |
| `pos-early.json`, `pos-late.json` | 1900 – 2023, 2041 – 2100 | daily positions |

"Every event" means all of the kinds below, for Sun, Moon, Mercury, Venus, Mars, Jupiter, Saturn, Uranus, Neptune, Pluto, Chiron, Rahu and Ketu.

## Events (`ev` lists)

Each event is one object, sorted by `j`. `T` is the kind:

- `ing` sign change: `p` body, `z` zodiac (`s` sidereal, `t` tropical), `s` new sign (0 Aries/Mesha … 11 Pisces/Meena), `r` true if the body was moving backwards (always true for Rahu and Ketu).
  `{"T":"ing","p":"Mars","z":"s","s":8,"r":false,"j":2454109.11161,"d":"2007-01-08","h":"20:11"}` (Mars enters Dhanu)
- `stn` station: `p` body (Mercury to Pluto, Chiron), `r` true = turns retrograde, false = turns direct, `lt`/`ls` where it stations.
- `asp` exact aspect: `p`, `q` bodies, `a` angle (0 conjunction, 60 sextile, 90 square, 120 trine, 180 opposition), `lt`/`ls` of `p`, `lt2`/`ls2` of `q`, `r`/`r2` retrograde flags. Planets get all five; the Moon gets 0, 90 and 180; Rahu and Ketu only 0 (a body opposite Rahu is listed as conjunct Ketu). Squares, trines and sextiles are listed both ways round (waxing and waning). The Moon–Sun square at elongation under 180° is the first quarter, over 180° the last quarter.
- `lun` new or full moon: `x` `New` or `Full`, `lt`/`ls` the Moon's longitude.
- `ecl` eclipse at greatest eclipse: `x` `Solar` or `Lunar`, `k` `Total`, `Annular`, `Hybrid`, `Partial` or `Penumbral`, `lt`/`ls` the Sun's longitude for solar and the Moon's for lunar eclipses.

## Other lists in `past.json` (and `index.html`, `home.json`)

- `orb`: `{"p":"Moon","k":"Perigee"|"Apogee","d","h","j","km"}` and `{"p":"Mercury"|"Venus"|"Earth"|"Mars","k":"Perihelion"|"Aphelion","d","h","j","r"}` (`r` in AU; Earth's is when the Sun looks closest or farthest).
- `nak`: `[j, d, h, body, nakshatra 0–26, 1 if entered moving backwards]`, every body except the Moon, sidereal.
- `sap`: `[j, d, h, "S" Shukla or "K" Krishna, end j, end d, end h]`, Saptami tithi start and end.

## Rebuilding

```
python tools/gen_events.py 2007-01-01 2023-11-12 past-raw.json /path/to/ephe
python tools/build_past.py past-raw.json .
```

`gen_events.py` needs pyswisseph and the Swiss Ephemeris files `sepl_18.se1`, `semo_18.se1`, `seas_18.se1`. `build_past.py` trims the output so it joins `index.html` and `home.json` without overlap.
