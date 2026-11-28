_yir_aggregate = aggregate


def _yir_summary(results, year):
    """Was die Karte über ein Jahr weiß: Fotos mit Ort, Orte (~10 km), Länder und Orte mit Namen."""
    from collections import Counter
    photos, cells, months, named, countries = 0, Counter(), [0] * 12, Counter(), set()
    for rows in results:
        for lat, lon, taken, _key, place in rows:
            if not str(taken or "").startswith(str(year)):
                continue
            photos += 1
            cells[(round(lat / 0.1), round(lon / 0.1))] += 1
            try:
                months[int(str(taken)[5:7]) - 1] += 1
            except ValueError:
                pass
            if place:
                parts = [p.strip() for p in str(place).split(",") if p.strip()]
                if parts:
                    named[parts[0][:30]] += 1
                    if len(parts) > 1:
                        countries.add(parts[-1])
    return {"photos": photos, "places": len(cells), "months": months, "countries": sorted(countries)[:200],
            "top": named.most_common(5)}


def aggregate(results):   # noqa: F811 - umhüllt: Jahreszahlen für Year in Review merken (nur wenn geteilt wird)
    out = _yir_aggregate(results)
    try:
        if yir.active():
            this = datetime.datetime.now().year
            for year in (this, this - 1):
                yir.review_data._write_json(yir.review_data.module_dir("travel-map") / f"summary-{year}.json", _yir_summary(results, year))
            yir.touch()
    except Exception:  # noqa: BLE001
        pass
    return out


def year_review(ctx):
    """Year in Review: wo deine Fotos des Jahres entstanden sind. Alles als Ort markiert (nur mit „Places“ sichtbar)."""
    t = ctx.t
    summary = yir.review_data._read_json(yir.review_data.module_dir("travel-map") / f"summary-{ctx.year}.json", None)
    if not summary:
        if ctx.year == ctx.today.year:
            rescan_now()          # einmal einlesen, dann kommen die Zahlen
        return None
    if not summary.get("photos") or not summary.get("places"):
        return None
    facts = [{"label": t("FOTOS MIT ORT", "PHOTOS WITH GPS", "FOTOS CON GPS"), "value": ctx.number(summary["photos"])}]
    if summary.get("countries"):
        facts.append({"label": t("LÄNDER", "COUNTRIES", "PAÍSES"), "value": ctx.number(len(summary["countries"])),
                      "note": ", ".join(summary["countries"][:3])[:28], "sensitive": "location"})
    best = max(range(12), key=lambda i: summary["months"][i])
    if summary["months"][best]:
        facts.append({"label": t("UNTERWEGS-MONAT", "BUSIEST MONTH", "MES MÁS VIAJERO"), "value": ctx.month(best + 1).upper()[:12],
                      "note": t(f"{summary['months'][best]} Fotos mit Ort", f"{summary['months'][best]} photos with GPS",
                                f"{summary['months'][best]} fotos con GPS"), "color": "amber"})
    screens = [{"id": "places", "layout": "chart", "label": t("ORTE AUF DER KARTE", "PLACES ON THE MAP", "LUGARES EN EL MAPA"),
                "sensitive": "location",
                "figure": {"value": ctx.number(summary["places"]), "caption": t("Orte mit Fotos", "places with photos", "lugares con fotos"),
                           "note": t("je etwa 10 km zusammengefasst", "grouped by about 10 km", "agrupados cada 10 km aprox.")},
                "series": {"heading": t("FOTOS MIT ORT JE MONAT", "PHOTOS WITH GPS BY MONTH", "FOTOS CON GPS POR MES"), "unit": "",
                           "points": ctx.months(summary["months"])},
                "facts": facts[:4]}]
    top = [row for row in summary.get("top") or [] if row[0]]
    if len(top) >= 2:
        screens.append({"id": "top-places", "layout": "ranked", "label": t("LIEBLINGSORTE", "FAVOURITE PLACES", "LUGARES FAVORITOS"),
                        "sensitive": "location", "heading": t("WO DIE MEISTEN FOTOS SIND", "WHERE MOST PHOTOS ARE", "DONDE HAY MÁS FOTOS"),
                        "items": [{"name": name, "value": n, "display": t(f"{n} Fotos", f"{n} photos", f"{n} fotos")} for name, n in top]})
    return {"title": "Travel Map", "source": t("Aus Travel Map", "From Travel Map", "De Travel Map"),
            "summary": {"label": t("ORTE", "PLACES", "LUGARES"), "value": ctx.number(summary["places"]), "unit": t("auf der Karte", "on the map", "en el mapa")},
            "screens": screens}
