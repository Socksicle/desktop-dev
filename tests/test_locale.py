"""Subscription expiry boundaries, independent of translated wording."""

from utils import locale
from utils.i18n import tr, trn


def test_expiry_display_distinguishes_unlimited_expired_and_partial_days():
    now = 1_000_000.0
    assert locale.format_subscription_subtitle(None, now) == ""
    assert locale.format_days_remaining(None, now) == tr("sub.unlimited")

    assert locale.format_subscription_subtitle(now, now) == tr("sub.expired")
    assert locale.format_days_remaining(now, now) == tr("sub.expired_long")

    for seconds, days in ((1, 1), (86_400, 1), (86_401, 2)):
        assert locale.format_subscription_subtitle(now + seconds, now) == tr("sub.expiring_days").format(days=days)
        assert locale.format_days_remaining(now + seconds, now) == trn("sub.days_left", days).format(n=days)
