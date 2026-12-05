"""Coverage lists the rule that was enabled at each beat."""

# A file invocation uses this checkout, just like the module entry point.
if not __package__:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pathlib import Path
import runpy

from watchdesk.core import compute_coverage

root = Path(__file__).resolve().parents[1]
fixture = runpy.run_path(str(root / "tests" / "test_watchdesk.py"))
case = fixture["WatchDeskTest"]()
case.setUp()
try:
    case.setup_base()
    for args in (
        ("register", str(root / "examples" / "rules-v2.json")),
        ("stop", "pair2", "--through-beat", "2", "--by", "lead", "--receipt", "STOP-V1"),
        ("enable", "pair2", "--version", "2026.11.26-v2", "--from-beat", "3",
         "--by", "ji-cheng", "--receipt", "START-V2"),
    ):
        code, output = case.cli(*args)
        assert code == 0, output
    beats = compute_coverage(case.desk().state(), "pair2", 2, 3)["beats"]
    assert [(beat["version"], beat["enablement_receipt_id"]) for beat in beats] == [
        ("2026.11.26-v1", "EN-P"), ("2026.11.26-v2", "START-V2")]
    print("The enablement switch is reflected between beat 2 and beat 3.")
finally:
    case.tearDown()
