def year_review(ctx):
    """Year in Review: Spielzeit und Erfolge des Jahres (aus dem eigenen Spieltagebuch und den Erfolgen)."""
    from datetime import date as _date
    with _data_lock:
        platforms = json.loads(json.dumps(_platforms))
        unlocks = json.loads(json.dumps(_unlocks))
        history = json.loads(json.dumps(_history))
    games = stats.all_games(platforms)
    if not games:
        return None
    flat = stats.all_unlocks(unlocks, games)
    today = ctx.today if ctx.year == ctx.today.year else _date(ctx.year, 12, 31)
    page = stats.year_page(games, flat, history, today)
    hours = page["minutes"] / 60
    if hours < 1 and not page["unlocks"]:
        return None
    t = ctx.t
    screens, media = [], {}
    facts = []
    if page["unlocks"]:
        facts.append({"label": t("ERFOLGE", "ACHIEVEMENTS", "LOGROS"), "value": ctx.number(page["unlocks"]),
                      "note": t("freigeschaltet", "unlocked", "desbloqueados")})
    if page["newGames"]:
        facts.append({"label": t("NEUE SPIELE", "NEW GAMES", "JUEGOS NUEVOS"), "value": ctx.number(page["newGames"]),
                      "note": t("zum ersten Mal gespielt", "played for the first time", "jugados por primera vez")})
    if page["perfectCount"]:
        facts.append({"label": "100 %", "value": ctx.number(page["perfectCount"]), "color": "green",
                      "note": t("Spiele komplett", "games completed", "juegos completados")})
    if page["rare"]:
        facts.append({"label": t("SELTENE ERFOLGE", "RARE ONES", "LOGROS RAROS"), "value": ctx.number(page["rare"]),
                      "note": t("unter 5 % der Spieler", "under 5% of players", "menos del 5 % de jugadores")})
    if hours >= 1:
        screens.append({
            "id": "playtime", "layout": "chart", "label": t("GESPIELT", "TIME PLAYED", "TIEMPO JUGADO"), "color": "violet",
            "figure": {"value": ctx.number(hours), "caption": t("Stunden gespielt", "hours played", "horas jugadas"),
                       "note": t("seit Gaming Stats mitzählt", "since Gaming Stats started counting", "desde que Gaming Stats cuenta")},
            "series": {"heading": t("STUNDEN JE MONAT", "HOURS BY MONTH", "HORAS POR MES"), "unit": t("Std.", "hours", "horas"),
                       "points": ctx.months([m["minutes"] / 60 for m in page["months"]])},
            "facts": facts[:4]})
    elif page["unlocks"]:
        screens.append({
            "id": "achievements", "layout": "chart", "label": t("ERFOLGE", "ACHIEVEMENTS", "LOGROS"), "color": "amber",
            "figure": {"value": ctx.number(page["unlocks"]), "caption": t("Erfolge freigeschaltet", "achievements unlocked", "logros desbloqueados")},
            "series": {"heading": t("ERFOLGE JE MONAT", "ACHIEVEMENTS BY MONTH", "LOGROS POR MES"), "unit": "",
                       "points": ctx.months([m["unlocks"] for m in page["months"]])},
            "facts": facts[1:4]})
    top = [g for g in page["top"] if g.get("name")]
    if hours >= 1:
        by_time = stats.minutes_between(history, _date(ctx.year, 1, 1), today)
        top_time = [stats.game_view(games.get(k) or {"key": k, "name": (history.get("names") or {}).get(k, k)}, m)
                    for k, m in by_time.most_common(5) if m >= 30]
        if len(top_time) >= 2:
            top = top_time
    if len(top) >= 2:
        items = []
        for i, game in enumerate(top[:5]):
            row = {"name": game["name"], "value": round((game.get("minutes") or 0) / 60, 1) or game.get("unlocks", 0)}
            if game.get("minutes"):
                row["display"] = t(f"{ctx.number(game['minutes'] / 60)} Std.", f"{ctx.number(game['minutes'] / 60)} h", f"{ctx.number(game['minutes'] / 60)} h")
            elif game.get("unlocks"):
                row["display"] = t(f"{game['unlocks']} Erfolge", f"{game['unlocks']} unlocks", f"{game['unlocks']} logros")
            got = yir.fetch_image(game.get("image") or game.get("cover"))
            if got:
                name = f"game-{i + 1}.{got[1]}"
                media[name] = got[0]
                row["image"] = name
            items.append(row)
        screens.append({"id": "top-games", "layout": "ranked", "label": t("MEISTGESPIELT", "MOST PLAYED", "MÁS JUGADOS"),
                        "color": "violet", "heading": t("DEINE TOP-SPIELE", "YOUR TOP GAMES", "TUS JUEGOS TOP"), "items": items})
    summary = ({"label": t("GESPIELT", "PLAYED", "JUGADO"), "value": ctx.number(hours), "unit": t("Stunden", "hours", "horas")}
               if hours >= 1 else {"label": t("ERFOLGE", "ACHIEVEMENTS", "LOGROS"), "value": ctx.number(page["unlocks"]), "unit": ""})
    return {"review": {"title": "Gaming", "source": t("Aus Gaming Stats", "From Gaming Stats", "De Gaming Stats"), "summary": summary, "screens": screens}, "media": media}
