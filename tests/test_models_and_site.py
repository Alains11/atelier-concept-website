"""Unit tests for models and the static site files.

Run: python -m pytest tests/test_models_and_site.py -q
"""
import re
from pathlib import Path

from models.booking import Booking
from models.state import State

ROOT = Path(__file__).resolve().parents[1]
TS = "2026-12-13T00:00:00.000000"


def test_state_to_dict_round_trip():
    state = State(id="state-1", created_at=TS, updated_at=TS, name="Massachusetts")
    data = state.to_dict()
    assert data["__class__"] == "State"
    assert data["name"] == "Massachusetts"
    assert data["created_at"] == "2026-12-13T00:00:00"


def test_booking_defaults_and_str():
    booking = Booking(id="b-1", created_at=TS, updated_at=TS,
                      user_id="u1", place_id="p1", status="confirmed")
    assert booking.status == "confirmed"
    assert str(booking).startswith("[Booking] (b-1)")


def test_static_pages_have_titles():
    pages = sorted((ROOT / "web_static").glob("*.html"))
    assert pages
    for page in pages:
        text = page.read_text(encoding="utf-8", errors="ignore")
        assert "<title>" in text.lower(), page.name


def test_local_asset_references_resolve():
    missing = []
    main_pages = ["index.html", "profile.html", "confirmation.html", "property.html"]
    for name in main_pages:
        page = ROOT / "web_static" / name
        text = page.read_text(encoding="utf-8", errors="ignore")
        for ref in re.findall(r'(?:src|href)="([^"]+)"', text):
            if ref.startswith(("http://", "https://", "#", "mailto:", "data:", "/", "${")):
                continue
            target = (page.parent / ref.split("#")[0].split("?")[0]).resolve()
            if ref.split("#")[0] and not target.exists():
                missing.append(f"{page.name} -> {ref}")
    assert missing == []
