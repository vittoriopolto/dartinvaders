from django.conf import settings
from django.db.models import F, Max, Q

from .aggregate import player_stats
from .models import Championship, Match, Team


def get_our_team():
    return Team.objects.filter(name__iexact=settings.OUR_TEAM_NAME).first()


def current_championship():
    """Il campionato in corso: quello con la partita più recente."""
    return (
        Championship.objects.filter(fixtures__isnull=False)
        .annotate(last=Max("fixtures__date"))
        .order_by(F("last").desc(nulls_last=True), "-id")
        .first()
    )


def our_player_stats(championship=None):
    """Classifica dei giocatori della nostra squadra (di un campionato, o di tutti)."""
    our = get_our_team()
    if our is None:
        return []
    matches = Match.objects.filter(
        Q(fixture__home_team=our) | Q(fixture__away_team=our)
    )
    if championship is not None:
        matches = matches.filter(fixture__championship=championship)
    matches = matches.select_related(
        "fixture", "fixture__home_team", "fixture__away_team",
        "home_p1", "home_p2", "away_p1", "away_p2",
    )
    return player_stats(matches, our.id)
