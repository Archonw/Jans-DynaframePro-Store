def year_review(ctx):
    """Year in Review: Hörstunden je Monat, beendete Bücher (Cover-Regal), meistgehörte Bücher/Podcasts.
    Alles aus den eigenen Hörsitzungen in Audiobookshelf (ganzes Jahr, auch rückwirkend)."""
    if not configured():
        return None
    data = year_stats(ctx.year, max_age=600)
    if not data or (data["hours"] < 1 and not data["finished"]):
        return None
    t = ctx.t
    values = settings()
    screens, media = [], {}

    def cover(item_id, slot):
        if not item_id:
            return None
        name = "c-" + re.sub(r"[^a-z0-9-]", "", str(item_id).lower())[:50]
        got = yir.cached_image(name)
        if not got:
            raw = cover_bytes(item_id, values)
            if raw:
                yir.keep_image(name, yir.shrink(raw, 720))
                got = yir.cached_image(name)
        if not got:
            return None
        file = f"{slot}.{got[1]}"
        media[file] = got[0]
        return file

    minutes = [0.0] * 12
    for day, mins in data["days"].items():
        minutes[int(day[5:7]) - 1] += mins
    best_day = max(data["days"].items(), key=lambda kv: kv[1], default=(None, 0))
    if data["hours"] >= 1:
        facts = []
        if data["finished"]:
            facts.append({"label": t("BEENDET", "FINISHED", "TERMINADOS"), "value": ctx.number(len(data["finished"])),
                          "note": t("Hörbücher zu Ende gehört", "audiobooks to the end", "audiolibros hasta el final")})
        if data["podcastHours"] >= 1 and data["bookHours"] >= 1:
            facts.append({"label": "PODCASTS", "value": t(f"{ctx.number(data['podcastHours'])} Std.", f"{ctx.number(data['podcastHours'])} h",
                                                          f"{ctx.number(data['podcastHours'])} h"),
                          "note": t("davon Podcasts", "of it podcasts", "de ellas pódcasts")})
        if best_day[0]:
            facts.append({"label": t("LÄNGSTER TAG", "LONGEST DAY", "DÍA MÁS LARGO"), "value": ctx.day(best_day[0]),
                          "note": t(f"{ctx.number(best_day[1] / 60, 1)} Std. gehört", f"{ctx.number(best_day[1] / 60, 1)} hours heard",
                                    f"{ctx.number(best_day[1] / 60, 1)} horas escuchadas"), "color": "amber"})
        listened_days = len([d for d, m in data["days"].items() if m >= 5])
        if listened_days:
            facts.append({"label": t("HÖRTAGE", "LISTENING DAYS", "DÍAS DE ESCUCHA"), "value": ctx.number(listened_days),
                          "note": t("mit mehr als 5 Minuten", "with more than 5 minutes", "con más de 5 minutos")})
        screens.append({
            "id": "hours", "layout": "chart", "label": t("GEHÖRT", "LISTENED", "ESCUCHADO"), "color": "amber",
            "figure": {"value": ctx.number(data["hours"]), "caption": t("Stunden zugehört", "hours of listening", "horas escuchando"),
                       "note": t("in Audiobookshelf", "in Audiobookshelf", "en Audiobookshelf")},
            "series": {"heading": t("STUNDEN JE MONAT", "HOURS BY MONTH", "HORAS POR MES"), "unit": t("Std.", "hours", "horas"),
                       "points": ctx.months([m / 60 for m in minutes])},
            "facts": facts[:4]})
    if len(data["finished"]) >= 2:
        items = []
        for i, book in enumerate(data["finished"][:6]):
            item = {"title": str(book.get("title") or "?")[:40]}
            if book.get("author"):
                item["caption"] = str(book["author"])[:24]
            image = cover(book.get("id"), f"finished-{i + 1}")
            if image:
                item["image"] = image
            items.append(item)
        latest = data["finished"][0]
        screens.append({
            "id": "finished", "layout": "shelf", "label": t("ZU ENDE GEHÖRT", "FINISHED", "TERMINADOS"), "color": "amber",
            "heading": t("Zuletzt beendet", "Finished most recently", "Los últimos terminados"),
            "figure": {"value": ctx.number(len(data["finished"])), "caption": t("Hörbücher beendet", "audiobooks finished", "audiolibros terminados")},
            "facts": [{"label": t("ZULETZT", "LATEST", "EL ÚLTIMO"), "value": ctx.day(datetime.fromtimestamp(latest["at"] / 1000).strftime("%Y-%m-%d")) if latest.get("at") else "",
                       "note": str(latest.get("title") or "")[:28]}] if latest.get("at") else [],
            "items": items})
    top = [i for i in data["top"] if i["seconds"] >= 1800][:5]
    if len(top) >= 2:
        rows = []
        for i, item in enumerate(top):
            hours = item["seconds"] / 3600
            row = {"name": str(item["title"])[:30], "value": round(hours, 1),
                   "display": t(f"{ctx.number(hours, 1)} Std.", f"{ctx.number(hours, 1)} h", f"{ctx.number(hours, 1)} h")}
            if item.get("author") and item["kind"] != "podcast":
                row["note"] = str(item["author"])[:70]
            elif item["kind"] == "podcast" and item.get("episodes"):
                row["note"] = t(f"Podcast, {item['episodes']} Folgen", f"Podcast, {item['episodes']} episodes", f"Pódcast, {item['episodes']} episodios")
            image = cover(item.get("id"), f"top-{i + 1}")
            if image:
                row["image"] = image
            rows.append(row)
        screens.append({"id": "top", "layout": "ranked", "label": t("AM LÄNGSTEN GEHÖRT", "MOST TIME WITH", "MÁS TIEMPO CON"),
                        "color": "amber", "heading": t("DEINE TOP-TITEL", "YOUR TOP TITLES", "TUS TÍTULOS TOP"), "items": rows})
    if not screens:
        return None
    summary = ({"label": t("GEHÖRT", "LISTENED", "ESCUCHADO"), "value": ctx.number(data["hours"]), "unit": t("Stunden", "hours", "horas")}
               if data["hours"] >= 1 else
               {"label": t("BEENDET", "FINISHED", "TERMINADOS"), "value": ctx.number(len(data["finished"])), "unit": t("Hörbücher", "audiobooks", "audiolibros")})
    return {"review": {"title": t("Hörbücher", "Audiobooks", "Audiolibros"), "source": t("Aus Audiobookshelf", "From Audiobookshelf", "De Audiobookshelf"),
                       "summary": summary, "screens": screens}, "media": media}
