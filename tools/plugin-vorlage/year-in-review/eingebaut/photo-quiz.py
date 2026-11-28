yir.wrap_finish(quiz.Game)   # jedes fertige Spiel zählt für Year in Review (nur wenn geteilt wird)


def year_review(ctx):
    """Year in Review: Spiele, Mitspieler, Rekord und die Siegerliste des Jahres."""
    return yir.games_review(ctx, "Photo Quiz", ctx.t("Aus Photo Quiz", "From Photo Quiz", "De Photo Quiz"),
                            ctx.t("FOTO-QUIZ", "PHOTO QUIZ", "QUIZ DE FOTOS"), "amber")
