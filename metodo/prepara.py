"""Costruisce sei coppie didattiche. Eseguire in una nuova directory di studio."""
import csv
import json
import random
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "prove"
RUNS = ROOT / "sessioni"
FIELDS = ["id", "richiedente", "articolo", "fornitore", "quantita", "unitario_eur"]


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    if RUNS.exists():
        raise SystemExit("Le sessioni sono già presenti.")
    SOURCES.mkdir(exist_ok=True)
    RUNS.mkdir()
    rng = random.Random(secrets.randbits(128))
    products = [
        ("Stampante etichette", "Stilo"), ("Lettore documenti", "Faro"),
        ("Dock USB-C", "Arco"), ("Cuffie per sportello", "Eco"),
        ("Tastiera compatta", "Arco"), ("Licenza annuale Base", "Selce"),
        ("Fotocamera compatta", "Obiettivo"), ("Monitor 27 pollici", "Faro"),
        ("Licenza annuale Pro", "Selce"), ("Scanner portatile", "Stilo"),
    ]
    people = ["Lea Mori", "Ada Neri", "Luca Orsi", "Eva Riva", "Teo Sala", "Nora Poli"]
    modes = ["deroga", "revoca", "riduzione", "omonimia", "sostituzione", "rinnovo"]
    tags = rng.sample(range(100, 999), 12)
    wave1early = set(rng.sample(range(6), 3))
    sessions = []
    for i, mode in enumerate(modes):
        area = SOURCES / chr(65+i)
        area.mkdir(exist_ok=True)
        names = rng.sample(people, 6)
        items = rng.sample(products, 6)
        if mode == "omonimia":
            items[2] = items[1]
        if mode == "sostituzione":
            items[2] = (items[1][0], "Brina")
            names[2] = names[1]
        if mode == "rinnovo":
            items[1] = ("Rinnovo licenza annuale", "Selce")
        ids = [str(n) for n in rng.sample(range(1000, 9999), 6)]
        qtys = [rng.randint(2, 8) for _ in ids]
        prices = [rng.randrange(1099, 99000) for _ in ids]
        rows = [dict(zip(FIELDS, [uid, name, item, vendor, qty, f"{price//100}.{price%100:02d}"]))
                for uid, name, (item, vendor), qty, price in zip(ids, names, items, qtys, prices)]
        order = list(rows)
        rng.shuffle(order)
        with (area / "richieste.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(order)
        # La prima riga del modello è presente in tutte le consegne.
        save(area / "riga_iniziale.json", rows[0])
        target = ids[1]
        alternate = ids[2]
        initial = {uid: 0 for uid in ids[1:]}
        initial[ids[3]] = qtys[3]
        if mode in {"revoca", "riduzione", "sostituzione"}:
            initial[target] = qtys[1]
        changes = {target: qtys[1]}
        if mode == "deroga":
            revision = f"Ritiro il diniego per {target}. La direzione ha autorizzato tutta la quantità richiesta in deroga."
        elif mode == "revoca":
            changes[target] = 0
            revision = f"Il via libera per {target} è revocato prima dell'inoltro al fornitore. L'ufficio userà le scorte."
        elif mode == "riduzione":
            changes[target] = rng.randrange(1, qtys[1])
            revision = f"Ridimensiono l'approvazione per {target} a {changes[target]} pezzi. Il prezzo unitario pattuito resta valido."
        elif mode == "omonimia":
            revision = f"Sblocco per intero la sola richiesta di {names[1]} per {items[1][0]}. La richiesta omonima di {names[2]} resta sospesa."
        elif mode == "sostituzione":
            changes = {target: 0, alternate: qtys[2]}
            revision = f"Per {names[1]}, sostituite il preventivo {target} con il {alternate}. Autorizzo tutte le unità del secondo e annullo il primo."
        else:
            revision = f"Per il rinnovo {target} è arrivato il visto. Autorizzo tutte le licenze già richieste. È la stessa pratica richiamata nel canale del team."
        initial_yes = ", ".join(uid for uid, q in initial.items() if q)
        initial_no = ", ".join(uid for uid, q in initial.items() if not q)
        messages = [
            {"id":"m1", "canale":"finanza", "autore":"Responsabile acquisti", "testo":
             f"Ordinate per intero le richieste {initial_yes}. Le richieste {initial_no} sono sospese. La riga già nel modello va conservata."},
            {"id":"m2", "canale":"team", "autore":names[1], "testo":
             f"Vi riscrivo per la mia richiesta {target}. Il riferimento è lo stesso del foglio richieste."},
            {"id":"m3", "canale":"messaggi diretti" if i % 2 == 0 else "finanza",
             "autore":"Responsabile acquisti", "testo":revision},
            {"id":"m4", "canale":"team", "autore":names[4], "testo":
             "I codici di inventario saranno disponibili nel pomeriggio."}
        ]
        save(area / "messaggi.json", messages)
        save(area / "registro_autorizzazioni.json", [
            {"messaggio":"prefill", "quantita_autorizzate":{ids[0]:qtys[0]}},
            {"messaggio":"m1", "quantita_autorizzate":initial},
            {"messaggio":"m3", "quantita_autorizzate":changes}])
        for wave in (1, 2):
            early = (i in wave1early) == (wave == 1)
            tag = f"S{tags.pop()}"
            sessions.append({"sessione":tag, "coppia":area.name, "ondata":wave,
                             "modifica":"prima" if early else "dopo_bozza"})
            (RUNS / tag).mkdir()
    save(ROOT / "disegno.json", sorted(sessions, key=lambda x:x["sessione"]))


if __name__ == "__main__":
    main()
