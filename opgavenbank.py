"""Opgavenbank: opgaven als tekst (met LaTeX), geordend in sets per periode.

Een set is bijvoorbeeld "Havo 5 wiskunde A - periode 2". De opgaven komen
binnen als JSON (gemaakt door Claude uit foto's of een pdf van het boek) en
worden per les klaargezet. Een les bewaart een kopie van de opgave plus het
bank_id; bestaat de opgave nog in de bank, dan wint de versie uit de bank.
"""

import json
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))

SCHEMA = """
CREATE TABLE IF NOT EXISTS bank_sets (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    naam TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS bank_opgaven (
    id     INTEGER PRIMARY KEY AUTOINCREMENT,
    set_id INTEGER NOT NULL REFERENCES bank_sets(id) ON DELETE CASCADE,
    data   TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_bank_set ON bank_opgaven(set_id);
"""

VELDEN = ("nummer", "titel", "paragraaf", "paragraaf_titel", "blz",
          "tekst", "figuur", "afbeelding", "antwoord")

# LaTeX-commando's die met b, f, n, r of t beginnen: met een enkele backslash
# zijn ze geldige JSON-escapes ("\frac" wordt formfeed + "rac") en gaan ze stil
# kapot. Dubbelzinnige commando's als \nu en \to staan er bewust niet bij.
_LATEX = (
    "bar|begin|beta|big|Big|binom|bmod|boxed|bullet|"
    "forall|frac|"
    "ne|neq|neg|notin|"
    "rangle|rho|right|rightarrow|rceil|rfloor|"
    "tan|tau|text|textbf|textit|tfrac|theta|times|triangle"
)
_BACKSLASH = re.compile(
    r'(\\\\)|\\(?=(?:' + _LATEX + r')(?![a-zA-Z]))|\\(?!["\\/bfnrt]|u[0-9a-fA-F]{4})'
)


class ImportFout(ValueError):
    """Melding die rechtstreeks aan de gebruiker getoond kan worden."""


def lees_json(tekst: str):
    t = tekst.strip().lstrip("\ufeff")
    blok = re.search(r"```[a-zA-Z]*\s*\n(.*?)```", t, re.S)
    if blok:
        t = blok.group(1).strip()
    t = _BACKSLASH.sub(lambda m: "\\\\", t)
    try:
        # strict=False: echte regeleindes binnen een tekst zijn toegestaan
        return json.loads(t, strict=False)
    except json.JSONDecodeError as e:
        raise ImportFout(
            f"Dit is geen geldige JSON (regel {e.lineno}, teken {e.colno}). "
            "Is de tekst volledig gekopieerd?"
        )


def _tekst(v) -> str:
    return "" if v is None else str(v).strip()


def normaliseer(o: dict) -> dict:
    """Ruwe invoer naar het vaste formaat; ImportFout als er niets te tonen is."""
    if not isinstance(o, dict):
        raise ImportFout("Elke opgave moet een object zijn met minstens een nummer.")
    uit = {k: _tekst(o.get(k)) for k in VELDEN}
    uit["paragraaf"] = uit["paragraaf"].lstrip("§ ")
    # Plaatjes in de JSON (data:-URI's) zijn door de browser al geüpload. Wat dan
    # geen bestaand upload-bestand is, zou alleen een kapot plaatje opleveren.
    if not (re.fullmatch(r"uploads/[\w-]+\.\w+", uit["afbeelding"])
            and os.path.isfile(os.path.join(BASE, uit["afbeelding"]))):
        if uit["afbeelding"] and not uit["figuur"]:
            uit["figuur"] = "zie boek"
        uit["afbeelding"] = ""
    delen = o.get("delen") or []
    if isinstance(delen, dict):
        delen = [{"letter": k, "tekst": v} for k, v in delen.items()]
    if not isinstance(delen, list):
        raise ImportFout(f"Opgave {uit['nummer']}: “delen” moet een lijst zijn.")
    uit["delen"] = []
    for i, d in enumerate(delen):
        letter, tekst = chr(97 + i), d
        if isinstance(d, dict):
            letter, tekst = _tekst(d.get("letter")) or letter, d.get("tekst")
        if _tekst(tekst):
            uit["delen"].append({"letter": letter, "tekst": _tekst(tekst)})
    if not uit["nummer"]:
        raise ImportFout("Er staat een opgave zonder “nummer” in.")
    if not (uit["tekst"] or uit["delen"] or uit["afbeelding"]):
        raise ImportFout(f"Opgave {uit['nummer']} heeft geen tekst.")
    return uit


def _sleutel(d: dict):
    return d["paragraaf"].lower(), d["nummer"].lower()


def _natuurlijk(s: str):
    return [int(x) if x.isdigit() else 0 for x in re.findall(r"\d+", s)]


def lijst_sets(con):
    rows = con.execute(
        """SELECT s.id, s.naam, COUNT(o.id) AS aantal
           FROM bank_sets s LEFT JOIN bank_opgaven o ON o.set_id = s.id
           GROUP BY s.id ORDER BY s.naam COLLATE NOCASE"""
    )
    return [dict(r) for r in rows]


def haal_set(con, set_id: int):
    s = con.execute("SELECT id, naam FROM bank_sets WHERE id=?", (set_id,)).fetchone()
    if not s:
        return None
    opg = [
        {**json.loads(r["data"]), "id": r["id"]}
        for r in con.execute(
            "SELECT id, data FROM bank_opgaven WHERE set_id=? ORDER BY id", (set_id,))
    ]
    # paragrafen op nummer; binnen een paragraaf de volgorde van importeren
    opg.sort(key=lambda o: _natuurlijk(o["paragraaf"]))
    return {**dict(s), "opgaven": opg}


def importeer(con, tekst: str, set_id=None) -> dict:
    """Alles of niets: eerst alles controleren, dan pas schrijven."""
    data = lees_json(tekst)
    naam = ""
    if isinstance(data, dict):
        naam = _tekst(data.get("set") or data.get("naam"))
        ruw = data["opgaven"] if "opgaven" in data else [data]
    else:
        ruw = data
    if not isinstance(ruw, list) or not ruw:
        raise ImportFout("Geen opgaven gevonden: “opgaven” ontbreekt of is leeg.")
    opgaven = [normaliseer(o) for o in ruw]

    if set_id is None:
        if not naam:
            raise ImportFout("Geen setnaam gevonden. Kies een bestaande set of zet “set” in de JSON.")
        rij = con.execute(
            "SELECT id FROM bank_sets WHERE lower(naam)=lower(?)", (naam,)).fetchone()
        set_id = rij["id"] if rij else con.execute(
            "INSERT INTO bank_sets(naam) VALUES (?)", (naam,)).lastrowid
    elif not con.execute("SELECT 1 FROM bank_sets WHERE id=?", (set_id,)).fetchone():
        raise ImportFout("Deze set bestaat niet meer.")

    bestaand = {}
    for r in con.execute("SELECT id, data FROM bank_opgaven WHERE set_id=?", (set_id,)):
        d = json.loads(r["data"])
        bestaand[_sleutel(d)] = (r["id"], d)
    nieuw = bijgewerkt = 0
    for o in opgaven:
        oud = bestaand.get(_sleutel(o))
        if oud:
            # een eerder geplakte figuur niet kwijtraken bij opnieuw importeren
            o["afbeelding"] = o["afbeelding"] or oud[1]["afbeelding"]
            con.execute("UPDATE bank_opgaven SET data=? WHERE id=?",
                        (json.dumps(o, ensure_ascii=False), oud[0]))
            bijgewerkt += 1
            bestaand[_sleutel(o)] = (oud[0], o)
        else:
            oid = con.execute("INSERT INTO bank_opgaven(set_id, data) VALUES (?,?)",
                              (set_id, json.dumps(o, ensure_ascii=False))).lastrowid
            bestaand[_sleutel(o)] = (oid, o)
            nieuw += 1
    return {"set_id": set_id, "nieuw": nieuw, "bijgewerkt": bijgewerkt}


def ververs_les(con, content: dict) -> None:
    """Zet in de les de actuele bankversie van elke klaargezette opgave."""
    for o in content.get("opgaven") or []:
        if not o.get("bank_id"):
            continue
        r = con.execute("SELECT data FROM bank_opgaven WHERE id=?", (o["bank_id"],)).fetchone()
        if r:
            o["opg"] = json.loads(r["data"])
