_yir_season = {"at": 0.0, "key": "", "matches": []}


def _yir_team_matches(team, codes, year):
    """Alle Pflichtspiele des eigenen Vereins im Kalenderjahr (ESPN-Spielplan, zwei Saisons), höchstens alle 12 h."""
    key = f"{team['id']}|{','.join(sorted(codes))}|{year}"
    if _yir_season["key"] == key and now() - _yir_season["at"] < 12 * 3600:
        return _yir_season["matches"]
    found = {}
    for code in codes:
        for season in (year - 1, year):
            try:
                data = leagues.get_json(f"{leagues.ESPN_SITE}/{code}/teams/{team['id']}/schedule", {"season": season})
            except Exception:  # noqa: BLE001 - ein Wettbewerb ohne Spielplan ist kein Fehler
                continue
            for event in (data or {}).get("events") or []:
                try:
                    event = json.loads(json.dumps(event))
                    comp = (event.get("competitions") or [{}])[0]
                    for c in comp.get("competitors") or []:
                        if isinstance(c.get("score"), dict):
                            c["score"] = c["score"].get("displayValue") or c["score"].get("value")
                    ids = {str(((c.get("team") or {}).get("id")) or "") for c in comp.get("competitors") or []}
                    if str(team["id"]) not in ids:
                        continue
                    home_is_us = any(c.get("homeAway") == "home" and str((c.get("team") or {}).get("id")) == str(team["id"])
                                     for c in comp.get("competitors") or [])
                    match = leagues.espn_match(event)
                    when = datetime.fromtimestamp(match["kickoff"] or 0)
                    if match["state"] != "post" or when.year != year or match["scoreHome"] is None:
                        continue
                    match.update(us_home=home_is_us, code=code)
                    found[match["id"]] = match
                except Exception:  # noqa: BLE001
                    continue
    matches = sorted(found.values(), key=lambda m: m["kickoff"])
    _yir_season.update(at=now(), key=key, matches=matches)
    return matches


def year_review(ctx):
    """Year in Review: das Jahr deines Vereins (Siege, Unentschieden, Niederlagen, Tore, höchster Sieg)."""
    values = settings()
    team = values["Team"]
    if not team or not team.get("id"):
        return None
    codes = {leagues.LEAGUES[team["league"]]["espn"]}
    codes |= {leagues.LEAGUES[l]["espn"] for l in values["Leagues"] if l in leagues.LEAGUES and leagues.LEAGUES[l]["espn"]}
    matches = _yir_team_matches(team, codes, ctx.year)
    if len(matches) < 2:
        return None
    t = ctx.t
    wins = draws = losses = scored = conceded = 0
    months = [0] * 12
    best = None
    for m in matches:
        us, them = (m["scoreHome"], m["scoreAway"]) if m["us_home"] else (m["scoreAway"], m["scoreHome"])
        scored += us
        conceded += them
        months[datetime.fromtimestamp(m["kickoff"]).month - 1] += us
        if us > them:
            wins += 1
            if best is None or (us - them, us) > best[0]:
                other = m["away"] if m["us_home"] else m["home"]
                best = ((us - them, us), m, f"{us}:{them}", other.get("short") or other.get("name") or "")
        elif us == them:
            draws += 1
        else:
            losses += 1
    name = team.get("short") or team["name"]
    facts = [{"label": t("SPIELE", "MATCHES", "PARTIDOS"), "value": ctx.number(len(matches))},
             {"label": t("TORE", "GOALS", "GOLES"), "value": f"{scored}:{conceded}",
              "note": t("geschossen : kassiert", "scored : conceded", "a favor : en contra")}]
    if best:
        facts.append({"label": t("HÖCHSTER SIEG", "BIGGEST WIN", "MAYOR VICTORIA"), "value": best[2], "color": "green",
                      "note": f"{t('gegen', 'v', 'vs')} {best[3]}"[:28]})
    facts.append({"label": t("PUNKTE", "POINTS", "PUNTOS"), "value": ctx.number(wins * 3 + draws),
                  "note": t("3 je Sieg, 1 je Remis", "3 a win, 1 a draw", "3 por victoria, 1 por empate")})
    record = f"{wins}-{draws}-{losses}"
    screens = [{"id": "record", "layout": "hero", "label": name.upper()[:26], "color": "green" if wins >= losses else "cyan",
                "figure": {"value": record[:9], "caption": t("Siege, Remis, Niederlagen", "wins, draws, defeats", "victorias, empates, derrotas"),
                           "note": t(f"{name} im Jahr {ctx.year}", f"{name} in {ctx.year}", f"{name} en {ctx.year}")[:60]},
                "facts": facts[:4]}]
    if scored:
        screens.append({"id": "goals", "layout": "chart", "label": t("TORE", "GOALS", "GOLES"), "color": "green",
                        "figure": {"value": ctx.number(scored), "caption": t(f"Tore für {name}", f"goals for {name}", f"goles de {name}")[:40]},
                        "series": {"heading": t("TORE JE MONAT", "GOALS BY MONTH", "GOLES POR MES"), "unit": t("Tore", "goals", "goles"),
                                   "points": ctx.months(months)}})
    return {"title": name[:32], "source": t("Aus Football Live", "From Football Live", "De Football Live"),
            "summary": {"label": t("BILANZ", "RECORD", "BALANCE"), "value": record[:9], "unit": name[:14]},
            "screens": screens}
