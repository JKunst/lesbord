# Lesbord

Digitaal lesbord voor wiskundelessen op het smartboard, in de huisstijl van het
Corderius College. Leerdoelen bovenin, daaronder een inklapbaar theorieblok, dan
de opgaven als knoppen met links de tekst en rechts een oneindig ruitjesbord, en
helemaal rechts de NumWorks-rekenmachine. Lessen zijn per klas geordend en worden
automatisch opgeslagen.

## Opgavenbank

Opgaven staan als tekst (met LaTeX) in een bank, in sets per periode. Eén keer
vullen, daarna per les kiezen.

**Vullen**: beginscherm → **Opgavenbank** → **+ Opgaven importeren**.
Kopieer de opdracht voor Claude, plak die in Claude samen met foto's of een pdf
van de opgaven, en open het bestand dat je terugkrijgt met **Bestand kiezen**. Opnieuw importeren werkt een opgave
met hetzelfde nummer in dezelfde paragraaf bij. Klik op een opgave om tekst,
antwoord of figuur aan te passen. Met **Exporteren** krijg je de set als JSON,
bijvoorbeeld voor een collega.

**Klaarzetten**: bij een nieuwe les met **Aanmaken en opgaven kiezen**, bij een
bestaande les met de lijstknop in het overzicht, of tijdens de les met
**Opgaven kiezen**. De volgorde waarin je ze aantikt is de volgorde in de les.

**Figuren** zitten als data-URI in de JSON (`afbeelding`), zowel bij importeren als
bij exporteren. Claude moet daarvoor code kunnen uitvoeren. Ontbreekt er een, dan
toont de opgave "Figuur ontbreekt nog"; plak hem één keer (Ctrl+V op de opgave)
en hij staat in alle lessen.

```json
{
  "set": "Havo 5 wiskunde A - periode 2",
  "opgaven": [
    {"nummer": "R12", "titel": "Bacteriën in een kweek", "paragraaf": "9.2",
     "paragraaf_titel": "Exponentiële groei", "blz": "48",
     "tekst": "Er geldt $N = 250 \\cdot 1,08^t$.",
     "delen": ["Bereken $N$ voor $t = 5$."],
     "figuur": "grafiek van N tegen t",
     "afbeelding": "data:image/png;base64,...", "antwoord": ""}
  ]
}
```

De bank staat in `lesbord.db`, niet in git: zet de boekteksten ook niet in de
repository. Een les bewaart een kopie van zijn opgaven en overleeft dus het
verwijderen van een set; een correctie in de bank komt wel in de les terug.

## Bediening tijdens de les

- **Startscherm**: verschijnt bij het openen van een les — links de
  afsprakenposter (eenmalig instellen, geldt voor alle lessen), rechts de
  startopdracht (per les). "Start de les" sluit het scherm en start meteen
  de timer op de ingestelde lesduur. Later opnieuw oproepen via de
  **Start** in het menu (☰) links bovenin.
- **Tekenen over blokken**: theorie, afspraken, startopdracht en de
  opgave-snippet hebben elk rechtsboven een potloodknopje. Aanzetten = tekenen
  in rood/blauw/zwart, met gum, ongedaan maken en wissen. De tekening wordt
  per les opgeslagen (bij de snippet per opgave) en scrollt mee met de inhoud.
- **Leerdoelen**: typ direct in de balk bovenaan.
- **Theorie**: typ of plak screenshots (Ctrl+V). Inklapbaar via het kopje.
- **Opgaven**: knoppen onder de theorie. **Opgaven kiezen** haalt ze uit de
  opgavenbank, `+` maakt een eigen opgave of leeg bord (klik links en plak
  een afbeelding), dubbelklik hernoemt. Elke opgave heeft een eigen bord.
  **A−/A+** maakt de tekst kleiner of groter, **Antwoord** verschijnt als de
  opgave een antwoord heeft.
- **Rekenmachine**: de knop rechtsboven toont of verbergt de NumWorks. Heeft
  internet nodig (simulator van numworks.com). Start in het Nederlands en in graden.
- **Menu** (☰, links bovenin): overzicht, start, roteren, quiz, slot, groepjes en
  huiswerkcontrole.
- **Roteren** (in het menu): volledig scherm met de vorige, huidige en volgende opgave naast
  elkaar en ruimte voor de uitwerking. Bladeren met de knoppen, de
  pijltjestoetsen of PageUp/PageDown; Esc sluit.
- **Bord**: pen (P), gum (G), verschuiven (H of rechtermuisknop slepen).
  Scrollen = omlaag, Shift+scroll = opzij, Ctrl+scroll = zoomen.
  `⌂` springt terug naar het beginpunt. Ctrl+Z = ongedaan maken.
- **Groepjes**: **Groepjes** in het menu opent een paneel met
  aanwezigheid (tik een naam aan = afwezig) en een hussel-knop voor
  groepjes van 2, 3 of 4. Namen zet je per klas op het beginscherm — of
  neem ze over uit de huiswerkcontrole (knop **↓ Uit huiswerkcontrole** in
  het namenvenster).
- **Huiswerkbalk**: onderin het menu van een les staat een groen/rood/grijs
  balkje met het klaspercentage gemaakt huiswerk (groen = gemaakt, rood =
  niet gemaakt, grijs = nog niet gecontroleerd). Klik erop voor eenzelfde
  balkje per controlemoment. De cijfers komen live uit de huiswerkcontrole
  en verschijnen alleen als er een klas met dezelfde naam bestaat.
- **Timer**: klik op de klok rechtsboven, kies een preset of aantal minuten.
  Onder de 5 minuten wordt hij rood.
- **Les kopiëren**: in het overzicht via de kopieerknop — handig als je dezelfde les aan
  meerdere klassen geeft (bord-inkt gaat mee, dus meestal kopieer je vóór de les).

## Huiswerkcontrole

De huiswerkcontrole-app draait mee onder **`/huiswerk/`** (op de VPS dus
`https://…/lesbord/huiswerk/`). Handig tijdens de les: open het lesbord op je
laptop en doe de huiswerkcheck op je telefoon — beide zitten achter hetzelfde
wachtwoord, dus je logt maar één keer in. Je opent het via de link
**Huiswerkcontrole ↗** op het startscherm of **Huiswerkcontrole** in
het menu (☰) van een les.

**Koppeling lesbord ↔ huiswerkcontrole** loopt via de **klasnaam** (dezelfde
naam in beide, hoofdletterongevoelig). Zolang die overeenkomt:

- neem je de leerlingnamen in het lesbord over uit de huiswerkcontrole met
  **↓ Uit huiswerkcontrole** in het namenvenster (leerlingenknop op het beginscherm), en
- zie je in het menu (☰) van een les de huiswerkbalk (groen/rood/grijs) met
  het klaspercentage, uitklapbaar per controlemoment.

Technisch is het de originele Flask-app (`huiswerk/`) die als sub-app in de
FastAPI-server is gemount; de data staat in `huiswerk.db` naast `lesbord.db`.
De eigen pincode van de huiswerk-app staat uit (de wachtwoordpagina van het
lesbord beveiligt alles). Wil je hem tóch los draaien: `python huiswerk/app.py`.

## Lokaal draaien

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --port 8600
# open http://localhost:8600
```

## Deploy op de VPS

```bash
sudo mkdir -p /opt/lesbord && sudo chown streamlit:streamlit /opt/lesbord
# kopieer main.py, opgavenbank.py, requirements.txt, static/ en huiswerk/ naar /opt/lesbord (git of scp)
# (wil je bestaande huiswerkdata meenemen? kopieer dan ook huiswerk.db mee)
cd /opt/lesbord
python3 -m venv venv
venv/bin/pip install -r requirements.txt

sudo cp lesbord.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now lesbord
```

### Nginx (subpad)

De frontend gebruikt uitsluitend relatieve URLs, dus een subpad werkt —
mits met slash aan het eind. Voeg toe aan je bestaande serverblok:

```nginx
location /lesbord/ {
    proxy_pass http://127.0.0.1:8600/;   # let op: slash aan het eind
    proxy_set_header Host $host;
    client_max_body_size 12m;            # voor het plakken van screenshots
}
# nette redirect zonder slash:
location = /lesbord { return 301 /lesbord/; }
```

**Belangrijk**: open de app altijd als `https://…/lesbord/` (mét slash),
anders kloppen de relatieve paden niet. De redirect hierboven vangt dat af.

### Beveiliging

Er zit een eenvoudige **wachtwoordpagina** vóór het lesbord (één gedeeld
wachtwoord, geen accounts). Zonder geldig cookie geeft `/` een redirect naar
`/login` en geven de `/api/*`-endpoints `401`. Na inloggen zet de server een
ondertekend cookie (30 dagen geldig); het geheim waarmee dat cookie wordt
ondertekend staat per installatie in `lesbord.db`.

Zet in productie een eigen wachtwoord via de omgevingsvariabele
`LESBORD_WACHTWOORD` (standaard `lesbord`). In de systemd-unit:

```ini
[Service]
Environment=LESBORD_WACHTWOORD=kies-hier-iets-sterks
```

Uitloggen kan via `/logout`. Omdat de app achter https draait, is het cookie
`HttpOnly` + `SameSite=Lax`.

Wil je liever géén wachtwoordpagina maar bijv. basic auth in nginx, dan kan dat
ook nog steeds:

```nginx
location /lesbord/ {
    auth_basic "Lesbord";
    auth_basic_user_file /etc/nginx/.htpasswd-lesbord;
    proxy_pass http://127.0.0.1:8600/;
    proxy_set_header Host $host;
    client_max_body_size 12m;
}
```

(`sudo htpasswd -c /etc/nginx/.htpasswd-lesbord jasper`)

## Data & back-up

- `lesbord.db` — SQLite met klassen, lessen (inkt als JSON) en de opgavenbank.
- `uploads/` — geplakte afbeeldingen.

Back-up = die twee dingen kopiëren. Eén cronregel is genoeg:

```bash
0 3 * * * tar czf /opt/backups/lesbord-$(date +\%F).tar.gz -C /opt/lesbord lesbord.db uploads
```

## Ideeën voor v2

- Roosterkoppeling: timer start automatisch op de lesduur van het uur.
- PDF-export van een les (doelen + theorie + borden) om te delen met leerlingen.
- Afbeeldingen ook óp het bord kunnen plakken en verschuiven.
- Magic-link login hergebruiken van bovenbouwsucces.nl i.p.v. basic auth.
