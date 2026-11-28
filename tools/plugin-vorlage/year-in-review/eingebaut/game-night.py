def year_review(ctx):
    """Year in Review: Spieleabende des Jahres aus der eigenen Liga (alle Partien mit Datum, auch nachgetragene)."""
    from datetime import datetime as _dt
    if league is None:
        return None
    t = ctx.t
    start, end = _dt(ctx.year, 1, 1).timestamp(), _dt(ctx.year + 1, 1, 1).timestamp()
    with league.lock:
        matches = [dict(m) for m in league.matches if start <= (m.get("ended") or 0) < end]
        games = {g["id"]: g.get("name") or "?" for g in league.games}
        people = {p["id"]: p.get("name") or "?" for p in league.players}
    if not matches:
        return None
    from collections import Counter
    plays, wins, joined, nights = Counter(), Counter(), Counter(), Counter()
    minutes = 0
    for m in matches:
        plays[games.get(m.get("game"), "?")] += 1
        for pid in m.get("players") or []:
            joined[people.get(pid, "?")] += 1
        if m.get("mode") != "coop":
            for pid in m.get("winners") or []:
                wins[people.get(pid, "?")] += 1
        nights[_dt.fromtimestamp(m.get("ended") or 0).strftime("%Y-%m-%d")] += 1
        minutes += m.get("minutes") or 0
    facts = [{"label": t("SPIELEABENDE", "GAME NIGHTS", "NOCHES DE JUEGO"), "value": ctx.number(len(nights)),
              "note": t("Tage mit Partien", "days with games", "días con partidas")},
             {"label": t("VERSCHIEDENE SPIELE", "DIFFERENT GAMES", "JUEGOS DISTINTOS"), "value": ctx.number(len(plays))}]
    if minutes >= 60:
        facts.append({"label": t("AM TISCH", "AT THE TABLE", "EN LA MESA"), "value": f"{ctx.number(minutes / 60)} h"})
    day, most = nights.most_common(1)[0]
    if most > 1:
        facts.append({"label": t("LÄNGSTER ABEND", "BIGGEST NIGHT", "NOCHE MÁS LARGA"), "value": ctx.day(day),
                      "note": t(f"{most} Partien", f"{most} games", f"{most} partidas"), "color": "amber"})
    months = [0] * 12
    for m in matches:
        months[_dt.fromtimestamp(m["ended"]).month - 1] += 1
    screens = [{"id": "games", "layout": "chart", "label": t("SPIELEABEND", "GAME NIGHT", "NOCHE DE JUEGOS"), "color": "amber",
                "figure": {"value": ctx.number(len(matches)), "caption": t("Partien gespielt", "games played", "partidas jugadas")},
                "series": {"heading": t("PARTIEN JE MONAT", "GAMES BY MONTH", "PARTIDAS POR MES"), "unit": "",
                           "points": ctx.months(months)},
                "facts": facts[:4]}]
    if len(plays) >= 2:
        screens.append({"id": "top-games", "layout": "ranked", "label": t("LIEBLINGSSPIELE", "FAVOURITE GAMES", "JUEGOS FAVORITOS"),
                        "color": "amber", "heading": t("AM HÄUFIGSTEN GESPIELT", "PLAYED MOST", "MÁS JUGADOS"),
                        "items": [{"name": n, "value": c, "display": t(f"{c} Partien", f"{c} games", f"{c} partidas")}
                                  for n, c in plays.most_common(5)]})
    if len(wins) >= 2:
        screens.append({"id": "champions", "layout": "ranked", "label": t("SIEGER", "CHAMPIONS", "CAMPEONES"), "color": "green",
                        "heading": t("DIE MEISTEN SIEGE", "MOST WINS", "MÁS VICTORIAS"),
                        "items": [{"name": n, "value": c, "display": t(f"{c} Siege", f"{c} wins", f"{c} victorias"),
                                   "note": t(f"{joined[n]} Partien mitgespielt", f"played {joined[n]} games", f"jugó {joined[n]} partidas")}
                                  for n, c in wins.most_common(5)]})
    return {"title": "Game Night", "source": t("Aus Game Night", "From Game Night", "De Game Night"),
            "summary": {"label": t("PARTIEN", "GAMES", "PARTIDAS"), "value": ctx.number(len(matches)), "unit": t("gespielt", "played", "jugadas")},
            "screens": screens}
