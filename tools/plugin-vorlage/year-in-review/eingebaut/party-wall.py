def year_review(ctx):
    """Year in Review: Partys des Jahres, hochgeladene Fotos, Reaktionen und die beliebtesten Fotos als Mosaik."""
    t = ctx.t
    parties = []
    try:
        folders = [f for f in PARTY_ROOT.iterdir() if f.is_dir()]
    except OSError:
        return None
    for folder in folders:
        meta = partylib.read_json(folder / "meta.json", {}) or {}
        started = meta.get("started") or 0
        photos = [p for p in (partylib.read_json(folder / "photos.json", []) or [])
                  if isinstance(p, dict) and p.get("st") == "ok" and datetime.datetime.fromtimestamp(p.get("at") or 0).year == ctx.year]
        if not photos and datetime.datetime.fromtimestamp(started).year != ctx.year:
            continue
        guests = partylib.read_json(folder / "guests.json", {}) or {}
        parties.append({"folder": folder, "meta": meta, "photos": photos, "guests": len(guests)})
    shots = sum(len(p["photos"]) for p in parties)
    if not shots:
        return None
    reactions = sum(sum((ph.get("r") or {}).values()) for p in parties for ph in p["photos"])
    guests = sum(p["guests"] for p in parties)
    biggest = max(parties, key=lambda p: len(p["photos"]))
    facts = [{"label": t("PARTYS", "PARTIES", "FIESTAS"), "value": ctx.number(len([p for p in parties if p["photos"]]))},
             {"label": t("GÄSTE", "GUESTS", "INVITADOS"), "value": ctx.number(guests), "note": t("mit dem Handy dabei", "joined on their phone", "con su móvil")}]
    if reactions:
        facts.append({"label": t("REAKTIONEN", "REACTIONS", "REACCIONES"), "value": ctx.number(reactions), "color": "amber"})
    when = datetime.datetime.fromtimestamp(biggest["meta"].get("started") or biggest["photos"][0]["at"]).strftime("%Y-%m-%d")
    facts.append({"label": t("GRÖSSTE PARTY", "BIGGEST PARTY", "MAYOR FIESTA"), "value": ctx.day(when),
                  "note": t(f"{len(biggest['photos'])} Fotos", f"{len(biggest['photos'])} photos", f"{len(biggest['photos'])} fotos")})
    screens = [{"id": "parties", "layout": "hero", "label": t("PARTY-FOTOS", "PARTY PHOTOS", "FOTOS DE FIESTA"), "color": "amber",
                "figure": {"value": ctx.number(shots), "caption": t("Fotos von Gästen", "photos from guests", "fotos de invitados"),
                           "note": t("auf der Party Wall geteilt", "shared on the Party Wall", "compartidas en la Party Wall")},
                "facts": facts[:4]}]
    ranked = sorted(((sum((ph.get("r") or {}).values()), ph["at"], p["folder"], ph) for p in parties for ph in p["photos"]),
                    key=lambda x: (-x[0], x[1]))
    media, items = {}, []
    for score, _at, folder, ph in ranked[:6]:
        data = yir.shrink(folder / "photos" / f"{ph['id']}.jpg", 900)
        if data:
            name = f"party-{len(items) + 1}.jpg"
            media[name] = data
            items.append({"image": name, "caption": (ph.get("cap") or "")[:28]})
    for item in items:
        if not item["caption"]:
            item.pop("caption")
    if len(items) >= 3:
        screens.append({"id": "best", "layout": "mosaic", "label": t("LIEBLINGSFOTOS", "CROWD FAVOURITES", "FAVORITAS"),
                        "heading": t("Die Fotos mit den meisten Reaktionen", "The photos with the most reactions", "Las fotos con más reacciones"),
                        "items": items})
    return {"review": {"title": "Party Wall", "source": t("Aus Party Wall", "From Party Wall", "De Party Wall"),
                       "summary": {"label": t("PARTY-FOTOS", "PARTY PHOTOS", "FOTOS FIESTA"), "value": ctx.number(shots), "unit": ""},
                       "screens": screens}, "media": media}
