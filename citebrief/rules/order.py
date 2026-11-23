"""Order and limits: rules O1 to O4, and the quiet-day test."""

import datetime as dt
from collections.abc import Callable
from dataclasses import dataclass, field

from citebrief.items import BriefItem
from citebrief.rules import Context, Group, Hit
from citebrief.rules.deadline import d1_late_emergency, d2_late_reply, d3_expiring
from citebrief.rules.money import m1_duplicate, m2_outlier, m3_due
from citebrief.rules.safety import is_gas_co, s1_safety

GROUP_ORDER: dict[Group, int] = {"safety": 0, "money": 1, "deadline": 2}  # O1
FAR_FUTURE = dt.datetime.max.replace(tzinfo=dt.UTC)

Rule = Callable[[BriefItem, Context], Hit | None]
MONEY_RULES: tuple[Rule, ...] = (m1_duplicate, m2_outlier, m3_due)
DEADLINE_RULES: tuple[Rule, ...] = (d2_late_reply, d3_expiring)


@dataclass(frozen=True)
class Ranked:
    item: BriefItem
    hit: Hit
    gas_co: bool = False

    @property
    def key(self) -> str:
        return self.item.key


@dataclass
class Ranking:
    act_today: list[Ranked] = field(default_factory=list)
    overflow: int = 0  # items left out by the O4 limit

    @property
    def safety(self) -> list[Ranked]:
        return [r for r in self.act_today if r.hit.group == "safety"]


def classify(item: BriefItem, ctx: Context) -> Ranked | None:
    """The first group that matches wins: safety, then money, then deadline (O1)."""
    hit = s1_safety(item, ctx)
    if hit is not None:
        late = d1_late_emergency(item, ctx)
        return Ranked(item, Hit("S1", "safety", hit.deadline, late=late), gas_co=is_gas_co(item))
    for rules in (MONEY_RULES, DEADLINE_RULES):
        hits = [h for rule in rules if (h := rule(item, ctx)) is not None]
        if hits:
            # Several rules in one group: the earliest deadline decides the order.
            return Ranked(item, min(hits, key=lambda h: h.deadline or FAR_FUTURE))
    return None


def sort_key(r: Ranked) -> tuple[int, dt.datetime, int, dt.datetime, str, str]:
    """O2: deadline, larger amount, older received_at, then source name and item ID."""
    amount = r.item.amount_cents
    return (
        GROUP_ORDER[r.hit.group],
        r.hit.deadline or FAR_FUTURE,
        -amount if amount is not None else 1,  # no amount sorts after every amount
        r.item.received_at,
        r.item.source,
        r.item.source_id,
    )


def rank(items: list[BriefItem], ctx: Context) -> Ranking:
    """O3: every item is ranked on its own; nothing is matched across sources."""
    ranked = sorted((r for item in items if (r := classify(item, ctx))), key=sort_key)
    safety = [r for r in ranked if r.hit.group == "safety"]
    others = [r for r in ranked if r.hit.group != "safety"]
    limit = ctx.settings.act_today_max  # O4: safety items do not count
    return Ranking(act_today=safety + others[:limit], overflow=max(0, len(others) - limit))


def overflow_line(count: int) -> str | None:
    if count == 0:
        return None
    return (
        "1 more item in the source tools"
        if count == 1
        else f"{count} more items in the source tools"
    )
