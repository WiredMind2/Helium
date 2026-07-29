"""Unit tests for reaction choice embed formatting."""

from __future__ import annotations

from bot_plugins.bot_choice import Reaction_Choice


def test_format_reaction_builds_embed_and_emoji_list() -> None:
    choice = Reaction_Choice.__new__(Reaction_Choice)
    data = {
        "title": "Lunch?",
        "description": "Vote below",
        "color": 0x00FF00,
        "reactions": [
            {"emoji": "🍕", "role": 1, "description": "Pizza"},
            {"emoji": "🥗", "role": 2, "description": "Salad"},
        ],
    }
    emb, emojis = choice.format_reaction(data)
    assert emb.title == "Lunch?"
    assert "🍕" in emb.description
    assert emojis == ["🍕", "🥗"]
