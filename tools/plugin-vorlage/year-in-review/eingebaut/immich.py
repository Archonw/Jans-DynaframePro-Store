def year_review(ctx):
    """Year in Review: wie viele Fotos (und Videos) an jedem Tag des Jahres aufgenommen wurden,
    aus den gewählten Alben bzw. der ganzen Immich-Bibliothek. Keine eigenen Karten:
    Year in Review zählt sie mit „Count all my photos“ zu seinen Fotos."""
    values = settings()
    if not (values["ServerUrl"] and values["ApiKey"]):
        return None
    if values["Source"] == "albums" and not values["Albums"]:
        return None
    albums = values["Albums"] if values["Source"] == "albums" else [None]
    span = {"takenAfter": f"{ctx.year}-01-01T00:00:00.000Z", "takenBefore": f"{ctx.year + 1}-01-01T00:00:00.000Z"}
    days, videos, seen = {}, 0, set()
    for kind in ("IMAGE", "VIDEO"):
        for album in albums[:MAX_QUERIES]:
            body = dict(span, type=kind, withExif=False)
            if album:
                body["albumIds"] = [album]
            for item in search_pages("/search/metadata", body, 500000):
                if not isinstance(item, dict) or not item.get("id") or item["id"] in seen or item.get("isTrashed"):
                    continue
                seen.add(item["id"])
                taken = str(item.get("localDateTime") or item.get("fileCreatedAt") or "")[:10]
                if not taken.startswith(str(ctx.year)):
                    continue
                if kind == "VIDEO" or item.get("type") == "VIDEO":
                    videos += 1
                else:
                    days[taken] = days.get(taken, 0) + 1
    if not days:
        return None
    photos = {"days": dict(sorted(days.items()))}
    if videos:
        photos["videos"] = videos
    return {"title": "Immich", "source": ctx.t("Aus Immich", "From Immich", "De Immich"), "photos": photos}
