"""All Panchtantra stories: 60 shorts (s01-s60) and the long YouTube tellings (y01-...)."""

from . import shorts_a, shorts_b, shorts_c, longs

SHORTS = shorts_a.STORIES + shorts_b.STORIES + shorts_c.STORIES
LONGS = longs.STORIES
ALL = {s.id: s for s in SHORTS + LONGS}
