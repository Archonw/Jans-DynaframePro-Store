_yir_seen = {"id": "", "since": 0.0, "key": "", "tick": 0.0}
_yir_follow_track = follow_track
_yir_fetch_cover = fetch_cover


def follow_track():   # noqa: F811 - umhüllt: zählt Lieder und Minuten für Year in Review
    _yir_follow_track()
    try:
        track = _np["track"]
        t = now()
        playing = bool(track) and track.get("state") == "playing"
        if playing and _yir_seen["tick"]:
            yir.add("minutes", min(t - _yir_seen["tick"], 30) / 60)
            if _yir_seen["key"]:
                yir.tally("top", _yir_seen["key"], min(t - _yir_seen["tick"], 30) / 60)
        _yir_seen["tick"] = t if playing else 0.0
        if playing and track.get("id") != _yir_seen["id"]:
            _yir_seen["id"] = track.get("id")
            title, artist = (track.get("title") or "").strip(), (track.get("artist") or "").strip()
            if title:
                _yir_seen["key"] = f"{title} – {artist}" if artist else title
                yir.add("items")
                url = track.get("cover") or ""
                yir.tally("top", _yir_seen["key"], 0, {"img": "c-" + cover_key(url) if url else ""})
    except Exception:  # noqa: BLE001
        pass


def fetch_cover(track):   # noqa: F811 - umhüllt: Cover fürs Jahr aufheben
    _yir_fetch_cover(track)
    try:
        url = track.get("cover") or ""
        key = cover_key(url) if url else ""
        hit = _covers.get(key) if key else None
        if hit:
            yir.keep_image("c-" + key, hit[0], hit[1])
    except Exception:  # noqa: BLE001
        pass


def year_review(ctx):
    """Year in Review: Stunden mit Liedtext auf dem Rahmen und die meistgesungenen Lieder mit Cover."""
    return yir.listening_review(ctx, "Sing-along", ctx.t("Aus Sing-along", "From Sing-along", "De Sing-along"),
                                ctx.t("MITGESUNGEN", "SUNG ALONG", "CANTADO"), ctx.t("MEISTGESUNGEN", "SUNG MOST", "LAS MÁS CANTADAS"))
