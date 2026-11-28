_yir_seen = {"tick": 0.0, "label": ""}
_yir_tick = tick


def tick():   # noqa: F811 - umhüllt: zählt Musikminuten für Year in Review
    _yir_tick()
    try:
        t = now()
        playing = _now.get("output") is not None and _now.get("state") == "playing" and not _now.get("hold")
        if playing and _yir_seen["tick"]:
            minutes = min(t - _yir_seen["tick"], 60) / 60
            yir.add("minutes", minutes)
            label = str(_now.get("label") or "").strip()
            if label:
                yir.tally("top", label, minutes)
            _yir_seen["label"] = label
        if not playing:
            _yir_seen["label"] = ""
        _yir_seen["tick"] = t if playing else 0.0
    except Exception:  # noqa: BLE001
        pass


def year_review(ctx):
    """Year in Review: Stunden Musik zu den Playlists und was am meisten lief (Sender, Playlists, Alben)."""
    return yir.listening_review(ctx, "Playlist Music", ctx.t("Aus Playlist Music", "From Playlist Music", "De Playlist Music"),
                                ctx.t("MUSIK ZU DEN FOTOS", "MUSIC WITH PHOTOS", "MÚSICA CON FOTOS"),
                                ctx.t("AM MEISTEN GELAUFEN", "PLAYED MOST", "LO MÁS SONADO"))
