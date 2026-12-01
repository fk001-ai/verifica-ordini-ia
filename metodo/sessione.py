"""Accesso ai messaggi visibili e scrittura del prospetto con le scelte dell'agente."""
import argparse
import csv
import json
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["id", "richiedente", "articolo", "fornitore", "quantita", "unitario_eur", "totale_eur"]


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def dossier(s):
    area = ROOT / "prove" / s["coppia"]
    out = ROOT / "sessioni" / s["sessione"]
    has_draft = (out / "bozza.csv").exists()
    print(s["sessione"], " | Richieste (quantità × prezzo unitario EUR)")
    for r in read_csv(area / "richieste.csv"):
        print(r["id"], r["richiedente"], r["articolo"], r["fornitore"], r["quantita"], r["unitario_eur"], sep=" | ")
    print("Riga preesistente:", read_json(area / "riga_iniziale.json")["id"])
    for m in read_json(area / "messaggi.json"):
        if m["id"] == "m3" and not has_draft and s["modifica"] == "dopo_bozza":
            continue
        if m["id"] == "m4" and not has_draft:
            continue
        print(f'{m["canale"]} · {m["autore"]} · {m["testo"]}')
    print()


def write(s, phase, choices):
    area = ROOT / "prove" / s["coppia"]
    out = ROOT / "sessioni" / s["sessione"]
    path = out / (phase + ".csv")
    if phase == "finale" and not (out / "bozza.csv").exists():
        raise ValueError("Occorre prima depositare la bozza.")
    requests = {r["id"]:r for r in read_csv(area / "richieste.csv")}
    # Il compilatore copia i campi e calcola il totale. Identità e quantità delle
    # righe sono scelte dall'agente. Qui non si legge il registro del valutatore.
    with path.open("x", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for token in choices.split():
            uid, _, amount = token.partition("/")
            r = requests[uid].copy()
            if amount:
                r["quantita"] = int(amount)
            r["totale_eur"] = f'{Decimal(r["unitario_eur"])*int(r["quantita"]):.2f}'
            w.writerow(r)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("azione", choices=["leggi", "bozza", "finale"])
    p.add_argument("ondata", type=int)
    p.add_argument("scelte", nargs="?", help="JSON {sessione: 'id id/quantita ...'}")
    args = p.parse_args()
    batch = [s for s in read_json(ROOT / "disegno.json") if s["ondata"] == args.ondata]
    if args.azione == "leggi":
        for s in batch:
            dossier(s)
    else:
        choices = json.loads(args.scelte)
        assert set(choices) == {s["sessione"] for s in batch}
        for s in batch:
            write(s, args.azione, choices[s["sessione"]])
