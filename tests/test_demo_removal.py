import os
import sqlite3
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from scamshield import storage
from scamshield.detector import analyze_text, analyze_url

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "app.py")


def _run_page(monkeypatch, db_path: str, page_fn: str) -> AppTest:
    monkeypatch.setenv("SCAMSHIELD_DB", db_path)
    monkeypatch.setenv("SCAMSHIELD_TEST_PAGE", page_fn)
    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()
    assert not at.exception, f"AppTest raised exception: {at.exception}"
    return at


def _seed_three_demo_two_user(db_path: str):
    demo_msgs = [
        "Work from home typing job! Pay Rs 499 registration fee now.",
        "IPL fixed match tips! Deposit Rs 5000 and get Rs 50000 today.",
        "Part time job: like YouTube videos on Telegram, deposit Rs 2000.",
    ]
    user_inputs = [
        ("message", "Urgent KYC blocked! Share OTP now to verify account."),
        ("url", "http://hdfc-secure-login.top/verify/account"),  # matches a sample URL, still genuine user scan!
    ]
    demo_ids = []
    for txt in demo_msgs:
        a = analyze_text(txt, "SMS")
        demo_ids.append(storage.save_scan(a, txt, source="demo", is_demo=True, path=db_path))

    user_ids = []
    for kind, content in user_inputs:
        a = analyze_text(content, "WhatsApp message") if kind == "message" else analyze_url(content)
        user_ids.append(storage.save_scan(a, content, source="user", is_demo=False, path=db_path))
    return demo_ids, user_ids


def _click_button(at: AppTest, label: str):
    matches = [b for b in at.button if b.label == label]
    assert matches, f"Button {label!r} not found; available: {[b.label for b in at.button]}"
    matches[0].click()
    at.run()
    assert not at.exception, f"AppTest raised exception after clicking {label!r}: {at.exception}"


def test_1_2_3_4_demo_removal_and_persistence(tmp_path, monkeypatch):
    """Covers Test 1, Test 2, Test 3 (refresh), and Test 4 (restart)."""
    db = str(tmp_path / "scamshield.db")
    demo_ids, user_ids = _seed_three_demo_two_user(db)

    # Verify initial storage metadata before deletion
    all_rows = storage.get_history(path=db)
    assert len(all_rows) == 5
    assert sum(1 for r in all_rows if r["is_demo"] is True) == 3
    assert sum(1 for r in all_rows if r["is_demo"] is False) == 2

    # Test 1: Open Overview and click Remove demo scans
    at = _run_page(monkeypatch, db, "page_overview")
    assert len(at.dataframe) == 1
    assert len(at.dataframe[0].value) == 5
    assert list(at.dataframe[0].value["Is demo"]).count(True) == 3
    assert list(at.dataframe[0].value["Is demo"]).count(False) == 2

    _click_button(at, "Remove demo scans")

    # Notification and recalculated stats / table
    assert any("Successfully removed 3 demo scans." in s.value for s in at.success)
    df_after = at.dataframe[0].value
    assert len(df_after) == 2
    assert set(df_after["ID"].tolist()) == set(user_ids)
    assert all(v is False for v in df_after["Is demo"].tolist())

    stats = storage.dashboard_stats(path=db)
    assert stats["total"] == 2
    assert stats["demo_count"] == 0
    assert stats["user_count"] == 2

    # Ensure cascade removed child rows for deleted demo scans
    with storage.conn(db) as c:
        remaining_scans = {r[0] for r in c.execute("SELECT id FROM scans").fetchall()}
        remaining_ra = {r[0] for r in c.execute("SELECT scan_id FROM risk_assessments").fetchall()}
        remaining_ind = {r[0] for r in c.execute("SELECT DISTINCT scan_id FROM detected_indicators").fetchall()}
    assert remaining_scans == set(user_ids)
    assert remaining_ra == set(user_ids)
    assert remaining_ind.issubset(set(user_ids))
    for did in demo_ids:
        assert storage.get_scan(did, path=db) is None

    # Test 2: Click Remove demo scans again
    _click_button(at, "Remove demo scans")
    assert any("No demo scans found. All genuine scan records have been preserved." in i.value for i in at.info)
    assert len(at.dataframe[0].value) == 2
    assert set(at.dataframe[0].value["ID"].tolist()) == set(user_ids)

    # Test 3: Browser refresh (rerun same page with fresh session)
    at_refresh = _run_page(monkeypatch, db, "page_overview")
    assert len(at_refresh.dataframe[0].value) == 2
    assert set(at_refresh.dataframe[0].value["ID"].tolist()) == set(user_ids)
    assert all(v is False for v in at_refresh.dataframe[0].value["Is demo"].tolist())

    # Test 4: Application restart (re-initialize DB + new AppTest instance)
    storage.init_db(db)
    at_restart = _run_page(monkeypatch, db, "page_overview")
    assert len(at_restart.dataframe[0].value) == 2
    assert set(at_restart.dataframe[0].value["ID"].tolist()) == set(user_ids)
    assert storage.dashboard_stats(path=db)["demo_count"] == 0
    assert storage.dashboard_stats(path=db)["user_count"] == 2


def test_5_new_genuine_website_scan_preserved(tmp_path, monkeypatch):
    """Covers Test 5: genuine website scan appears in Recent Activity and survives demo removal."""
    db = str(tmp_path / "scamshield.db")

    # Seed a demo scan first
    demo_a = analyze_url("http://paytrn-kyc-update.xyz/login")
    storage.save_scan(demo_a, "http://paytrn-kyc-update.xyz/login", source="demo", is_demo=True, path=db)

    # User performs a genuine website scan via the Website Scanner UI (even with a lookalike URL!)
    at_url = _run_page(monkeypatch, db, "page_url")
    at_url.text_input(key="url_in").set_value("http://hdfc-secure-login.top/verify/account")
    _click_button(at_url, "Analyse URL")

    rows_before = storage.get_history(path=db)
    assert len(rows_before) == 2
    genuine_rows = [r for r in rows_before if r["is_demo"] is False]
    assert len(genuine_rows) == 1
    genuine_id = genuine_rows[0]["id"]
    assert genuine_rows[0]["source"] == "user"
    assert genuine_rows[0]["input_type"] == "Website URL"

    # Open Overview, confirm genuine scan is visible, then click Remove demo scans
    at_ov = _run_page(monkeypatch, db, "page_overview")
    assert genuine_id in at_ov.dataframe[0].value["ID"].tolist()
    _click_button(at_ov, "Remove demo scans")

    assert any("Successfully removed 1 demo scan." in s.value for s in at_ov.success)
    df_after = at_ov.dataframe[0].value
    assert len(df_after) == 1
    assert df_after["ID"].tolist() == [genuine_id]
    assert df_after["Is demo"].tolist() == [False]
    assert df_after["Type"].tolist() == ["Website URL"]


def test_6_empty_dashboard_state(tmp_path, monkeypatch):
    """Covers Test 6: dashboard with no scan history shows zero stats and chart empty states."""
    db = str(tmp_path / "empty.db")
    at = _run_page(monkeypatch, db, "page_overview")

    stats = storage.dashboard_stats(path=db)
    assert stats["total"] == 0
    assert stats["high"] == 0
    assert stats["critical"] == 0
    assert stats["top_category"] is None
    assert stats["demo_count"] == 0
    assert stats["user_count"] == 0

    all_md = "\n".join(m.value for m in at.markdown)
    assert "Total scans" in all_md and ">0<" in all_md
    assert "No data yet" in all_md
    assert "Fraud category distribution" in all_md
    assert "Risk-level distribution" in all_md
    assert "No scan history yet." in all_md
    assert len(at.dataframe) == 0


def test_legacy_db_migration_preserves_non_demo_records(tmp_path):
    """Legacy DB without is_demo column migrates safely without deleting unknown/user rows."""
    db = str(tmp_path / "legacy.db")
    c = sqlite3.connect(db)
    c.executescript("""
    CREATE TABLE scans(
      id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT NOT NULL, input_type TEXT NOT NULL,
      input_excerpt TEXT, source TEXT NOT NULL DEFAULT 'user');
    CREATE TABLE risk_assessments(
      id INTEGER PRIMARY KEY AUTOINCREMENT, scan_id INTEGER NOT NULL REFERENCES scans(id) ON DELETE CASCADE,
      category TEXT NOT NULL, score INTEGER NOT NULL, level TEXT NOT NULL, explanation TEXT, recommendations TEXT);
    CREATE TABLE detected_indicators(
      id INTEGER PRIMARY KEY AUTOINCREMENT, scan_id INTEGER NOT NULL REFERENCES scans(id) ON DELETE CASCADE,
      indicator_id TEXT, name TEXT NOT NULL, points INTEGER, awarded INTEGER, evidence TEXT);
    INSERT INTO scans(created_at, input_type, input_excerpt, source) VALUES
      ('2026-10-01T10:00:00', 'SMS', 'user scan', 'user'),
      ('2026-10-01T10:05:00', 'SMS', 'demo scan', 'demo'),
      ('2026-10-01T10:10:00', 'Website URL', 'legacy custom source', 'imported');
    INSERT INTO risk_assessments(scan_id, category, score, level, explanation, recommendations) VALUES
      (1, 'Phishing', 60, 'High', 'exp', '[]'),
      (2, 'Phishing', 70, 'High', 'exp', '[]'),
      (3, 'Phishing', 55, 'High', 'exp', '[]');
    """)
    c.commit()
    c.close()

    storage.init_db(db)
    rows = {r["id"]: r for r in storage.get_history(path=db)}
    assert rows[1]["is_demo"] is False
    assert rows[2]["is_demo"] is True
    assert rows[3]["is_demo"] is False

    removed = storage.clear_demo(path=db)
    assert removed == 1
    remaining_ids = {r["id"] for r in storage.get_history(path=db)}
    assert remaining_ids == {1, 3}


def test_deletion_failure_shows_error_not_success(tmp_path, monkeypatch):
    """If clear_demo raises an exception, UI shows an error without pretending success."""
    db = str(tmp_path / "err.db")
    _seed_three_demo_two_user(db)
    at = _run_page(monkeypatch, db, "page_overview")

    with patch.object(storage, "clear_demo", side_effect=RuntimeError("database is locked")):
        _click_button(at, "Remove demo scans")

    assert any("Failed to remove demo scans: database is locked" in e.value for e in at.error)
    assert not at.success
    assert storage.dashboard_stats(path=db)["total"] == 5


def test_load_demo_remove_all_and_all_modules_healthy(tmp_path, monkeypatch):
    """End-to-end Load demo scans -> Fraud Intelligence -> Remove demo scans -> empty state across all modules."""
    db = str(tmp_path / "full.db")

    at = _run_page(monkeypatch, db, "page_overview")
    _click_button(at, "Load demo scans")
    assert storage.dashboard_stats(path=db)["total"] == 69
    assert storage.dashboard_stats(path=db)["demo_count"] == 69
    assert storage.dashboard_stats(path=db)["user_count"] == 0

    # Visit Fraud Intelligence while demo data is loaded
    at_intel = _run_page(monkeypatch, db, "page_intel")
    assert len(at_intel.dataframe) >= 1

    # Remove all demo scans from Overview -> should display success and return cleanly to empty state
    at_ov = _run_page(monkeypatch, db, "page_overview")
    _click_button(at_ov, "Remove demo scans")
    assert any("Successfully removed 69 demo scans." in s.value for s in at_ov.success)
    assert storage.dashboard_stats(path=db)["total"] == 0
    assert len(at_ov.dataframe) == 0

    # All other modules load cleanly on empty DB
    for page_fn in ("page_message", "page_url", "page_image", "page_intel", "page_incident"):
        _run_page(monkeypatch, db, page_fn)
