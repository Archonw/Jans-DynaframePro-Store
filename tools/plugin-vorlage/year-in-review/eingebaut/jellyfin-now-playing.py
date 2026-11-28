def _yir_user_id(values):
    name = values["UserName"].lower()
    for user in jf_get("/Users", values=values) or []:
        if str(user.get("Name", "")).lower() == name:
            return user.get("Id")
    return None


def _yir_played(values, user_id, types, year):
    """Gesehene/gehörte Items, deren letzte Wiedergabe in `year` liegt (neueste zuerst)."""
    out, start = [], 0
    first, last = f"{year}-01-01", f"{year}-12-31T99"
    while start < 20000:
        query = urllib.parse.urlencode({
            "Recursive": "true", "IncludeItemTypes": types, "Filters": "IsPlayed",
            "SortBy": "DatePlayed", "SortOrder": "Descending", "EnableUserData": "true",
            "Fields": "ProductionYear", "EnableImages": "false", "StartIndex": start, "Limit": 500})
        page_ = jf_get(f"/Users/{user_id}/Items?{query}", values=values, timeout=30) or {}
        rows = page_.get("Items") or []
        for row in rows:
            played = str((row.get("UserData") or {}).get("LastPlayedDate") or "")
            if not played:
                continue
            if played < first:
                return out
            if played <= last:
                row["_played"] = played[:10]
                out.append(row)
        if len(rows) < 500:
            break
        start += 500
    return out


def _yir_poster(values, item_id):
    """Poster eines Films/einer Serie (cache im Year-in-Review-Ordner)."""
    if not item_id or not re.match(r"^[0-9a-fA-F-]{8,40}$", str(item_id)):
        return None
    name = "p-" + str(item_id).lower().replace("-", "")[:40]
    got = yir.cached_image(name)
    if got:
        return got
    try:
        data = jf_get(f"/Items/{item_id}/Images/Primary?maxHeight=720&quality=85", binary=True, values=values)
    except Exception:  # noqa: BLE001 - kein Poster: Titel auf schlichtem Umschlag
        return None
    yir.keep_image(name, yir.shrink(data, 720))
    return yir.cached_image(name)


def year_review(ctx):
    """Year in Review: was der eingestellte Benutzer in Jellyfin im Jahr gesehen (und gehört) hat.
    Zählt jedes Item einmal, und zwar im Jahr seiner letzten Wiedergabe (das kennt Jellyfin)."""
    values = cfg()
    if not configured(values):
        return None
    user_id = _yir_user_id(values)
    if not user_id:
        raise RuntimeError(f"Jellyfin user {values['UserName']} not found")
    t = ctx.t
    watched = _yir_played(values, user_id, "Movie,Episode", ctx.year)
    films = [r for r in watched if r.get("Type") == "Movie"]
    episodes = [r for r in watched if r.get("Type") == "Episode"]
    minutes = [0.0] * 12
    for row in watched:
        minutes[int(row["_played"][5:7]) - 1] += (row.get("RunTimeTicks") or 0) / 6e8
    hours = sum(minutes) / 60
    series = {}
    for row in episodes:
        key = row.get("SeriesId") or row.get("SeriesName")
        if key:
            hit = series.setdefault(key, {"name": row.get("SeriesName") or "?", "id": row.get("SeriesId"), "n": 0})
            hit["n"] += 1
    top_series = sorted(series.values(), key=lambda s: -s["n"])
    screens, media = [], {}

    def cover(item_id, slot):
        got = _yir_poster(values, item_id)
        if not got:
            return None
        name = f"{slot}.{got[1]}"
        media[name] = got[0]
        return name

    if hours >= 1:
        facts = []
        if films:
            facts.append({"label": t("FILME", "FILMS", "PELÍCULAS"), "value": ctx.number(len(films)),
                          "note": t("zu Ende gesehen", "watched to the end", "vistas hasta el final")})
        if episodes:
            facts.append({"label": t("FOLGEN", "EPISODES", "EPISODIOS"), "value": ctx.number(len(episodes)),
                          "note": t(f"aus {len(series)} Serien", f"from {len(series)} series", f"de {len(series)} series")})
        if watched:
            longest = max(watched, key=lambda r: r.get("RunTimeTicks") or 0)
            if longest.get("Type") == "Movie" and (longest.get("RunTimeTicks") or 0) > 0:
                facts.append({"label": t("LÄNGSTER FILM", "LONGEST FILM", "LA MÁS LARGA"),
                              "value": t(f"{ctx.number(longest['RunTimeTicks'] / 6e8)} Min.",
                                         f"{ctx.number(longest['RunTimeTicks'] / 6e8)} min",
                                         f"{ctx.number(longest['RunTimeTicks'] / 6e8)} min"),
                              "note": str(longest.get("Name") or "")[:28], "color": "amber"})
        screens.append({
            "id": "watched", "layout": "chart", "label": t("GESEHEN", "WATCHED", "VISTO"), "color": "violet",
            "figure": {"value": ctx.number(hours), "caption": t("Stunden Filme und Serien", "hours of films and series",
                                                               "horas de películas y series"),
                       "note": t("Jeder Titel einmal, im Jahr der letzten Wiedergabe", "Each title once, in the year it was last played",
                                 "Cada título una vez, el año en que se vio por última vez")},
            "series": {"heading": t("STUNDEN JE MONAT", "HOURS BY MONTH", "HORAS POR MES"), "unit": t("Std.", "hours", "horas"),
                       "points": ctx.months([m / 60 for m in minutes])},
            "facts": facts[:4]})
    if len(top_series) >= 2:
        items = []
        for i, show in enumerate(top_series[:6]):
            item = {"title": show["name"][:40],
                    "caption": t(f"{show['n']} Folgen", f"{show['n']} episodes", f"{show['n']} episodios")}
            image = cover(show["id"], f"series-{i + 1}")
            if image:
                item["image"] = image
            items.append(item)
        screens.append({
            "id": "series", "layout": "shelf", "label": t("SERIEN", "SERIES", "SERIES"), "color": "cyan",
            "heading": t("Am meisten geschaut", "Watched the most", "Lo más visto"),
            "figure": {"value": ctx.number(len(series)), "caption": t("Serien", "series", "series")},
            "facts": [{"label": t("FOLGEN", "EPISODES", "EPISODIOS"), "value": ctx.number(len(episodes))},
                      {"label": t("SPITZENREITER", "TOP SERIES", "LA PRIMERA"), "value": t(f"{top_series[0]['n']} Folgen", f"{top_series[0]['n']} episodes", f"{top_series[0]['n']} episodios"),
                       "note": top_series[0]["name"][:28]}],
            "items": items})
    if len(films) >= 2:
        items = []
        for i, film in enumerate(films[:6]):
            item = {"title": str(film.get("Name") or "?")[:40], "caption": ctx.day(film["_played"])}
            image = cover(film.get("Id"), f"film-{i + 1}")
            if image:
                item["image"] = image
            items.append(item)
        screens.append({
            "id": "films", "layout": "shelf", "label": t("FILME", "FILMS", "PELÍCULAS"), "color": "amber",
            "heading": t("Zuletzt gesehen", "Watched most recently", "Las últimas vistas"),
            "figure": {"value": ctx.number(len(films)), "caption": t("Filme gesehen", "films watched", "películas vistas")},
            "items": items})
    songs = []
    if values["IncludeMusic"]:
        songs = _yir_played(values, user_id, "Audio", ctx.year)
        artists = {}
        for song in songs:
            name = (song.get("AlbumArtist") or (song.get("Artists") or [""])[0] or "").strip()
            if name:
                hit = artists.setdefault(name, {"n": 0, "album": song.get("AlbumId")})
                hit["n"] += 1
        top = sorted(artists.items(), key=lambda kv: -kv[1]["n"])[:5]
        if len(top) >= 2:
            items = []
            for i, (name, info) in enumerate(top):
                row = {"name": name[:30], "value": info["n"],
                       "display": t(f"{info['n']} Lieder", f"{info['n']} songs", f"{info['n']} canciones")}
                image = cover(info["album"], f"artist-{i + 1}")
                if image:
                    row["image"] = image
                items.append(row)
            screens.append({"id": "music", "layout": "ranked", "label": t("GEHÖRT", "LISTENED TO", "ESCUCHADO"), "color": "green",
                            "heading": t("MEISTGEHÖRT", "MOST HEARD", "LO MÁS ESCUCHADO"),
                            "figure": {"value": ctx.number(len(songs)), "caption": t("verschiedene Lieder", "different songs", "canciones distintas")},
                            "items": items})
    if not screens:
        return None
    if hours >= 1:
        summary = {"label": t("GESEHEN", "WATCHED", "VISTO"), "value": ctx.number(hours), "unit": t("Stunden", "hours", "horas")}
    elif films or episodes:
        summary = {"label": t("GESEHEN", "WATCHED", "VISTO"), "value": ctx.number(len(films) + len(episodes)), "unit": t("Titel", "titles", "títulos")}
    else:
        summary = {"label": t("GEHÖRT", "HEARD", "ESCUCHADO"), "value": ctx.number(len(songs)), "unit": t("Lieder", "songs", "canciones")}
    return {"review": {"title": "Jellyfin", "source": t("Aus Jellyfin Now Playing", "From Jellyfin Now Playing", "De Jellyfin Now Playing"),
                       "summary": summary, "screens": screens[:6]}, "media": media}
