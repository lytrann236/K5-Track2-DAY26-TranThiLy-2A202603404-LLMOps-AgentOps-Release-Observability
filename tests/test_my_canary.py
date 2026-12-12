import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lab.canary import StickyRouter


def test_sticky_cohort_persists_across_percent_changes():
    router = StickyRouter(salt="logix")
    router.set_percent(50)
    sessions = [f"ticket-{i}" for i in range(20)]
    initial = {sid: router.assign(sid) for sid in sessions}

    router.set_percent(100)
    assert all(router.assign(sid) == initial[sid] for sid in sessions)

    router.set_percent(0)
    assert all(router.assign(sid) == initial[sid] for sid in sessions)


def test_abort_blocks_new_canary_and_returns_sorted_active_sessions():
    router = StickyRouter(salt="logix")
    router.set_percent(50)
    active_canary = []
    for i in range(15):
        sid = f"sess-{i:02d}"
        if router.assign(sid) == "canary":
            active_canary.append(sid)

    router.end_session(active_canary[0])
    drained = router.abort()

    assert router.aborted is True
    assert router.canary_percent == 0
    assert drained == sorted(active_canary[1:])
    assert router.assign("brand-new-session") == "stable"
