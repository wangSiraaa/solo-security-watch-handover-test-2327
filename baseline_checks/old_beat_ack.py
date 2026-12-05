"""A processing receipt attributed to an earlier beat cannot cover a later beat."""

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
    for args in (
        ("init",),
        ("register", str(root / "examples" / "rules-v1.json")),
        ("enable", "pair2", "--version", "2026.11.26-v1", "--from-beat", "1",
         "--by", "song", "--receipt", "START-V1"),
        ("load", fixture["PREFIX"]),
        ("register", str(root / "examples" / "rules-v2.json")),
        ("stop", "pair2", "--through-beat", "2", "--by", "lead", "--receipt", "STOP-V1"),
        ("enable", "pair2", "--version", "2026.11.26-v2", "--from-beat", "3",
         "--by", "ji-cheng", "--receipt", "START-V2"),
        ("tick", "--beats", "4"),
        ("ack", "--beat", "2", "--through-seq", "2", "--rule", "pair2",
         "--by", "song", "--receipt", "LATE-2"),
    ):
        code, output = case.cli(*args)
        assert code == 0, output
    before, after = compute_coverage(case.desk().state(), "pair2", 2, 3)["beats"]
    assert "LATE-2" in before["processing_receipt_ids"]
    assert "LATE-2" not in after["processing_receipt_ids"] and not after["covered"]
    print("The late receipt remains on beat 2 and does not cover beat 3.")
finally:
    case.tearDown()
