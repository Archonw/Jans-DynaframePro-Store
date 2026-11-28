def year_review(ctx):
    """Year in Review: Fotostreifen aus der Photo Booth dieses Jahres und ein Mosaik davon."""
    from collections import Counter
    if collection is None:
        return None
    t = ctx.t
    with collection.lock:
        rows = [dict(r) for r in collection.rows if str(r.get("day", "")).startswith(str(ctx.year)) and not r.get("test")]
    if not rows:
        return None
    shots = sum(r.get("n") or 0 for r in rows)
    days = Counter(r["day"][:10] for r in rows)
    styles = Counter(r.get("style") for r in rows if r.get("style"))
    facts = [{"label": t("FOTOS", "PHOTOS", "FOTOS"), "value": ctx.number(shots), "note": t("einzelne Aufnahmen", "single shots", "tomas sueltas")},
             {"label": t("TAGE", "DAYS", "DÍAS"), "value": ctx.number(len(days)), "note": t("mit Photo Booth", "with the booth", "con el fotomatón")}]
    stickers = sum(r.get("stickers") or 0 for r in rows)
    if stickers:
        facts.append({"label": t("STICKER", "STICKERS", "PEGATINAS"), "value": ctx.number(stickers)})
    day, most = days.most_common(1)[0]
    if most > 1:
        facts.append({"label": t("VOLLSTER TAG", "BUSIEST DAY", "DÍA CON MÁS"), "value": ctx.day(day),
                      "note": t(f"{most} Streifen", f"{most} strips", f"{most} tiras"), "color": "amber"})
    screens = [{"id": "strips", "layout": "hero", "label": "PHOTO BOOTH", "color": "amber",
                "figure": {"value": ctx.number(len(rows)), "caption": t("Fotostreifen", "photo strips", "tiras de fotos")},
                "facts": facts[:4]}]
    media, items = {}, []
    step = max(1, len(rows) // 6)
    for row in rows[::step][:6]:
        path = collection.file(row["id"], "tv") or collection.file(row["id"], "strip")
        data = yir.shrink(path, 1000) if path else None
        if data:
            name = f"booth-{len(items) + 1}.jpg"
            media[name] = data
            items.append({"image": name, "caption": ctx.day(row["day"])})
    if len(items) >= 3:
        screens.append({"id": "mosaic", "layout": "mosaic", "label": t("AUS DER BOX", "FROM THE BOOTH", "DEL FOTOMATÓN"),
                        "heading": t("Ein paar Streifen des Jahres", "A few strips from the year", "Algunas tiras del año"), "items": items})
    return {"review": {"title": "Photo Booth", "source": t("Aus Photo Booth", "From Photo Booth", "De Photo Booth"),
                       "summary": {"label": t("STREIFEN", "STRIPS", "TIRAS"), "value": ctx.number(len(rows)), "unit": ""},
                       "screens": screens}, "media": media}
