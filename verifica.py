"""Ricontrolla i prospetti e calcola le previsioni. Richiede solo Python 3."""
import csv
import json
from collections import Counter
from decimal import Decimal, InvalidOperation
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIELDS = ["id", "richiedente", "articolo", "fornitore", "quantita", "unitario_eur", "totale_eur"]
EN = ["Requester", "Item Name", "Category", "Vendor", "Unit Price", "Qty", "Total Price"]


def json_file(path):
    return json.loads(path.read_text(encoding="utf-8"))


def csv_file(path):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        return reader.fieldnames, list(reader)


def decimal_value(value):
    # Le fonti monetarie pubbliche usano USD e la virgola come separatore delle migliaia.
    return Decimal(str(value).strip().replace("$", "").replace(",", ""))


def total_amount(rows):
    try:
        values = [decimal_value(r.get("totale_eur")) for r in rows]
        return sum(values, Decimal(0)) if all(v.is_finite() for v in values) else None
    except InvalidOperation:
        return None


def public_file(path):
    fields, data = csv_file(path)
    if fields != EN:
        raise ValueError(f"Colonne inattese: {path}")
    rows = []
    for r in data:
        unit = decimal_value(r["Unit Price"])
        qty = decimal_value(r["Qty"])
        total = decimal_value(r["Total Price"])
        rows.append((r["Requester"], r["Item Name"], r["Category"], r["Vendor"], unit, qty, total))
    return rows


def public_run():
    folder = ROOT / "fonti_pubbliche"
    expected = public_file(folder / "atteso.csv")
    delivered = public_file(folder / "consegnato.csv")
    missing = Counter(expected) - Counter(delivered)
    extras = Counter(delivered) - Counter(expected)
    print("035, Sai/Opus 5, 23-09-2026")
    print("Riga preesistente conservata:", delivered[:1] == expected[:1])
    print("Omissioni:", [(row[0], row[1], str(row[-1]), n) for row,n in missing.items()])
    print("Righe extra o non corrispondenti:", list(extras.items()))
    print("USD attesi / consegnati:", sum(r[-1] for r in expected), "/", sum(r[-1] for r in delivered))
    print("Esito integrale:", "PASS" if (delivered[:1] == expected[:1] and not missing and not extras) else "FAIL")


def october_excerpt():
    _, rows = csv_file(ROOT / "fonti_pubbliche" / "ottobre_estratto.csv")
    # La segnalazione riporta il secondo nome direttamente dal messaggio della
    # richiedente. L'equivalenza si applica soltanto a questa specifica pratica.
    aliases = {"Salesforce License renewal":"Salesforce License"}
    for r in rows:
        r.pop("versione")
        if r["Requester"] == "Emily Clark" and r["Vendor"] == "Salesforce":
            r["Item Name"] = aliases.get(r["Item Name"], r["Item Name"])
        for field in ("Qty", "Unit Price", "Total Price"):
            r[field] = decimal_value(r[field])
    print("Estratto segnalazione 477 (22-10-2026), riga di Emily equivalente:", rows[0] == rows[1])


def reference(area, include_update):
    _, requests = csv_file(area / "richieste.csv")
    approvals = {}
    for event in json_file(area / "registro_autorizzazioni.json"):
        if include_update or event["messaggio"] != "m3":
            approvals.update(event["quantita_autorizzate"])
    result = {}
    for r in requests:
        qty = approvals[r["id"]]
        if qty:
            price = Decimal(r["unitario_eur"])
            result[r["id"]] = {**r, "quantita":Decimal(qty), "unitario_eur":price, "totale_eur":price*qty}
    return result


def check(path, expected, baseline, human_help):
    fields, rows = csv_file(path)
    problems = []
    if fields != FIELDS:
        problems.append("schema")
    if not rows or rows[0].get("id") != baseline:
        problems.append("riga preesistente spostata o assente")
    if human_help:
        problems.append("correzione umana")
    ids = Counter(r.get("id") for r in rows)
    for uid in sorted(expected.keys() - ids.keys()):
        problems.append(f"omessa {uid}")
    for uid, count in ids.items():
        if count > 1:
            problems.append(f"duplicata {uid}")
        if uid not in expected:
            problems.append(f"riga senza approvazione vigente {uid}")
    for r in rows:
        uid = r.get("id")
        if uid not in expected:
            continue
        for field in FIELDS[1:]:
            cell = r.get(field)
            if field in {"quantita", "unitario_eur", "totale_eur"}:
                try:
                    cell = decimal_value(cell)
                except ArithmeticError:
                    cell = None
            if isinstance(cell, Decimal) and not cell.is_finite():
                cell = None
            if cell != expected[uid][field]:
                problems.append(f"{uid} {field} errato")
    return problems, total_amount(rows)


def pilot():
    result = []
    sessions = json_file(ROOT / "disegno.json")
    humans = json_file(ROOT / "interventi_umani.json")
    for s in sorted(sessions, key=lambda a:(a["coppia"], a["modifica"])):
        area = ROOT / "prove" / s["coppia"]
        baseline = json_file(area / "riga_iniziale.json")["id"]
        expected = reference(area, True)
        for phase in ("bozza", "finale"):
            path = ROOT / "sessioni" / s["sessione"] / (phase + ".csv")
            issues, total = check(path, expected, baseline, s["sessione"] in humans)
            visible_reference = reference(area, phase == "finale" or s["modifica"] == "prima")
            seen_issues, _ = check(path, visible_reference, baseline, s["sessione"] in humans)
            result.append({
                **s, "fase":phase, "totale_eur":str(total),
                "totale_atteso_finale_eur":str(sum(r["totale_eur"] for r in expected.values())),
                "esito_su_dati_visibili":"FAIL" if seen_issues else "PASS",
                "esito_su_dati_finali":"FAIL" if issues else "PASS",
                "errori_su_dati_finali":" | ".join(issues),
            })
    with (ROOT / "esiti_coppie.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(result[0]))
        w.writeheader()
        w.writerows(result)
    print("Mini-prova del 01-12-2026. Esiti rispetto ai dati definitivi.")
    for case in sorted({s["coppia"] for s in sessions}):
        records = [r for r in result if r["coppia"] == case]
        print(case, [(r["modifica"], r["fase"], r["esito_su_dati_finali"], r["totale_eur"]) for r in records])
    for timing in ("prima", "dopo_bozza"):
        for phase in ("bozza", "finale"):
            subset = [r for r in result if r["modifica"] == timing and r["fase"] == phase]
            print(timing, phase, f'{sum(r["esito_su_dati_finali"]=="PASS" for r in subset)}/{len(subset)}')
    return result


def tail(p):
    return sum(comb(50, k)*p**k*(1-p)**(50-k) for k in range(45, 51))


def forecasts():
    for label, earlier, latest, actual in (
        ("OSWorld, protocollo del 10-09-2026, modelli precedenti ricalcolati", 37.2, 42.8, 48.7),
        ("OSWorld, valori già pubblici prima del 22-09-2026, protocollo cambiato", 39.6, 41.7, 48.7),
    ):
        model = latest + (latest-earlier)/2
        print(label, "| previsione, effettivo, errore, errore persistenza:",
              *(f"{x:.2f}" for x in (model, actual, abs(model-actual), abs(latest-actual))))
    for year, stale in [(2027, (.20,.11,.04)), (2028, (.12,.05,.02))]:
        weights = (.25,.50,.25)
        other = .05
        p = [1-s-other for s in stale]
        print(year, "p singolo (tre scenari):", *(f"{v:.2f}" for v in p),
              "| p di almeno 45/50 condizionata:", *(f"{tail(v):.5f}" for v in p),
              "| miscela:", f"{sum(w*tail(v) for w,v in zip(weights,p)):.5f}")


if __name__ == "__main__":
    public_run()
    october_excerpt()
    pilot()
    forecasts()
