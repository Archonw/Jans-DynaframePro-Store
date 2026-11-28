yir.wrap_finish(trivia.Game)   # jedes fertige Spiel zählt für Year in Review (nur wenn geteilt wird)


def year_review(ctx):
    """Year in Review: Spiele, Mitspieler, Rekord und die Siegerliste des Jahres."""
    return yir.games_review(ctx, "Trivia Night", ctx.t("Aus Trivia Night", "From Trivia Night", "De Trivia Night"),
                            ctx.t("QUIZABENDE", "TRIVIA NIGHTS", "NOCHES DE TRIVIA"), "cyan")
