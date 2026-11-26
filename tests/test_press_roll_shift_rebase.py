from sheetgrade.press_roll_release import (
    LabReservationLedger,
    PressRollReleaseService,
    build_wet_baseline,
    confirm_press_roll_break,
)


def meter(reel, period, counter, vacuum=47.0, **changes):
    return dict(line="PM1", reel=reel, period=period, counter=counter, ingested=period,
                speed=1000, vacuum_kpa=vacuum, consistency=.82, steady=True,
                spliced=False, ready=True) | changes


def post_samples(count=6, start=10):
    values = [47.0, 47.2, 47.1, 47.3, 47.0, 47.2]
    return [meter(f"N{start+i}", start + i, 10 + i, values[i]) for i in range(count)]


def test_continuous_break_is_confirmed_but_gap_is_not_mixed_in():
    rows = [meter("A", 8, 8, 42), meter("B", 9, 9, 42.1),
            meter("C", 10, 10, 47), meter("D", 11, 11, 47.2)]
    broken = confirm_press_roll_break(rows, {"at": 10})
    assert broken["confirmed"] is True
    assert broken["before_reel"] == "B" and broken["after_reel"] == "C"

    gapped = rows[:2] + [meter("C", 30, 10, 47), meter("D", 31, 11, 47.2)]
    report = confirm_press_roll_break(gapped, {"at": 10}, max_gap=15)
    assert report["confirmed"] is False
    assert report["continuity_reason"] == "SAMPLING_GAP"

    baseline = build_wet_baseline(gapped, break_at=10, min_samples=2, max_gap=15)
    assert baseline["sample_count"] == 2
    assert baseline["periods"] == [30, 31]


def test_closed_pre_break_retains_decision_while_queued_reel_is_rebaselined():
    old = dict(reel="OLD", line="PM1", period=9, mass_kg=500, closed=True,
               state="继续生产", reason="IN_CONTROL", priority=0, review_slot=None)
    queued = dict(reel="Q1", line="PM1", period=11, mass_kg=620, probability=.82,
                  model_ready=True, feature_reason="ESTIMATED", critical=False,
                  critical_evidence=True)
    result = PressRollReleaseService().run(
        batch_id="B", meters=post_samples() + [meter("OLD", 8, 8, 42), meter("OLD", 9, 9, 42.1)],
        reels=[old, queued], change={"at": 10}, prior_results=[old], min_samples=3)
    by_reel = {row["reel"]: row for row in result["records"]}
    assert by_reel["OLD"]["baseline_generation"] == "PRE_CHANGE"
    assert by_reel["OLD"]["state"] == "继续生产"
    assert by_reel["Q1"]["baseline_generation"] == "POST_CHANGE"
    assert by_reel["Q1"]["support_segment"] == "POST_CHANGE"


def test_cross_roll_reel_reports_post_segment_and_insufficient_goes_to_measurement_review():
    rows = [meter("X", 8, 8, 42), meter("X", 9, 9, 42.1), meter("X", 12, 12, 47.0)]
    reel = dict(reel="X", line="PM1", start_period=8, end_period=12, mass_kg=700)
    result = PressRollReleaseService().run(
        batch_id="C", meters=rows, signals=rows, reels=[reel],
        change={"at": 10}, min_samples=6, provisional_samples=4)
    row = result["records"][0]
    assert row["state"] == "测点复核"
    assert row["reason"] == "PRESS_ROLL_EVIDENCE_INSUFFICIENT"
    assert row["evidence_segment"]["periods"] == [12]
    assert row["evidence_segment"]["spans_roll_break"] is True
    assert row["support_segment"] == "POST_CHANGE"


def test_rerunning_same_batch_does_not_duplicate_lab_occupation():
    ledger = LabReservationLedger(capacity=2, per_line=2)
    reels = [dict(reel="R1", line="PM1", period=10, mass_kg=600, probability=.9,
                  model_ready=True, feature_reason="X", critical=False, critical_evidence=True),
             dict(reel="R2", line="PM1", period=11, mass_kg=700, probability=.8,
                  model_ready=True, feature_reason="X", critical=False, critical_evidence=True)]
    service = PressRollReleaseService(ledger)
    first = service.run(batch_id="IDEM", meters=post_samples(), reels=reels,
                        change={"at": 10}, min_samples=2, capacity=2)
    count_after_first = ledger.occupied_count
    second = service.run(batch_id="IDEM", meters=post_samples(), reels=reels,
                         change={"at": 10}, min_samples=2, capacity=2)
    assert count_after_first == 2
    assert second["idempotent_replay"] is True
    assert ledger.occupied_count == count_after_first
    assert [r["review_slot"] for r in second["records"]] == [1, 2]
    assert len(first["reservations"]) == len(second["reservations"]) == 2
