yir.wrap_finish(quiz.Game)   # jedes fertige Spiel zählt für Year in Review (nur wenn geteilt wird)


def year_review(ctx):
    """Year in Review: Spiele, Mitspieler, Rekord und die Siegerliste des Jahres."""
    return yir.games_review(ctx, "Music Quiz", ctx.t("Aus Music Quiz", "From Music Quiz", "De Music Quiz"),
                            ctx.t("MUSIK-QUIZ", "MUSIC QUIZ", "QUIZ MUSICAL"), "violet")
