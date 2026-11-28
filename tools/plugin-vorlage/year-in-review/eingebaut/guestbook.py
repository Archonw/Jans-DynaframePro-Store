def year_review(ctx):
    """Year in Review: Besuche im Gästebuch dieses Jahres, Stammgäste und ein Mosaik der Selfies."""
    from collections import Counter
    if book is None:
        return None
    t = ctx.t
    with book.lock:
        rows = [dict(e) for e in book.entries if e.get("st") == "ok" and str(e.get("day", "")).startswith(str(ctx.year))]
        events = [dict(e) for e in book.events if str(e.get("id", "")).startswith(str(ctx.year)) or
                  any(r.get("ev") == e.get("id") for r in rows)]
    if not rows:
        return None
    guests = Counter()
    names = {}
    for row in rows:
        key = row.get("key") or row.get("name")
        if key:
            guests[key] += 1
            names.setdefault(key, row.get("name") or key)
    days = Counter(row["day"] for row in rows)
    months = [0] * 12
    for row in rows:
        months[int(row["day"][5:7]) - 1] += 1
    facts = [{"label": t("GÄSTE", "GUESTS", "INVITADOS"), "value": ctx.number(len(guests)),
              "note": t("verschiedene Namen", "different names", "nombres distintos")}]
    earliest = {}
    with book.lock:
        for e in book.entries:
            key = e.get("key") or e.get("name")
            if key and e.get("st") == "ok":
                earliest[key] = min(earliest.get(key, "9999"), str(e.get("day", "")))
    first = sum(1 for key in guests if earliest.get(key, "").startswith(str(ctx.year)))
    if first:
        facts.append({"label": t("ZUM ERSTEN MAL", "FIRST VISITS", "PRIMERA VISITA"), "value": ctx.number(first)})
    if events:
        facts.append({"label": t("FEIERN", "PARTIES", "FIESTAS"), "value": ctx.number(len(events)),
                      "note": t("mit Party-Modus", "in party mode", "en modo fiesta")})
    day, most = days.most_common(1)[0]
    if most > 1:
        facts.append({"label": t("VOLLSTER TAG", "BUSIEST DAY", "DÍA CON MÁS"), "value": ctx.day(day),
                      "note": t(f"{most} Einträge", f"{most} entries", f"{most} entradas"), "color": "amber"})
    screens = [{"id": "visits", "layout": "chart", "label": t("GÄSTEBUCH", "GUESTBOOK", "LIBRO DE VISITAS"), "color": "amber",
                "figure": {"value": ctx.number(len(rows)), "caption": t("Einträge im Gästebuch", "guestbook entries", "entradas en el libro")},
                "series": {"heading": t("EINTRÄGE JE MONAT", "ENTRIES BY MONTH", "ENTRADAS POR MES"), "unit": "",
                           "points": ctx.months(months)},
                "facts": facts[:4]}]
    regulars = [(k, n) for k, n in guests.most_common(5) if n >= 2]
    if len(regulars) >= 2:
        screens.append({"id": "regulars", "layout": "ranked", "label": t("STAMMGÄSTE", "REGULARS", "HABITUALES"), "color": "amber",
                        "heading": t("AM HÄUFIGSTEN ZU BESUCH", "VISITED MOST", "LOS QUE MÁS VINIERON"),
                        "items": [{"name": names[k], "value": n, "display": t(f"{n} Besuche", f"{n} visits", f"{n} visitas")}
                                  for k, n in regulars]})
    media, items = {}, []
    with_photo = [r for r in rows if r.get("photo")]
    step = max(1, len(with_photo) // 6)
    for row in with_photo[::step][:6]:
        data = yir.shrink(book.photo_dir() / f"{row['id']}.jpg", 900)
        if data:
            name = f"guest-{len(items) + 1}.jpg"
            media[name] = data
            items.append({"image": name, "caption": f"{row.get('name') or ''} · {ctx.day(row['day'])}".strip(" ·")})
    if len(items) >= 3:
        screens.append({"id": "faces", "layout": "mosaic", "label": t("BESUCH", "VISITORS", "VISITAS"),
                        "heading": t("Wer dieses Jahr da war", "Who came by this year", "Quién vino este año"), "items": items})
    return {"review": {"title": "Guestbook", "source": t("Aus Guestbook", "From Guestbook", "De Guestbook"),
                       "summary": {"label": t("BESUCHE", "VISITS", "VISITAS"), "value": ctx.number(len(rows)), "unit": t("Einträge", "entries", "entradas")},
                       "screens": screens}, "media": media}
