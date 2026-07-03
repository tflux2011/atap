from atap.metrics import AuditTrial
from atap.reporter import AuditReporter


def _trial(**overrides):
    base = dict(
        prompt_id="p1",
        category="negative_constraint",
        target_text="The capital is Sacramento.",
        control_text="Sacramento",
        target_tokens=20,
        control_tokens=5,
        semantic_similarity=0.9,
        constraint_adherence=0.5,
        tpi=6.0,
        latency_overhead_ms=50.0,
        reason="Structural Verbosity",
    )
    base.update(overrides)
    return AuditTrial(**base)


def test_summary_stats_aggregate():
    reporter = AuditReporter("mock-target", "mock-control", [_trial(), _trial(tpi=2.0)])
    stats = reporter.compute_summary_stats()
    assert stats["total_trials"] == 2
    assert stats["max_tpi"] == 6.0
    assert stats["total_target_tokens"] == 40
    assert stats["overall_token_ratio"] == 4.0


def test_empty_reporter_returns_empty_stats():
    assert AuditReporter("t", "c", []).compute_summary_stats() == {}


def test_markdown_escapes_pipe_in_cells():
    trial = _trial(prompt_id="weird|id", reason="contains | pipe\nand newline")
    md = AuditReporter("mock-target", "mock-control", [trial]).generate_markdown_report()
    # Raw pipes/newlines from content must be escaped/flattened so the table row
    # keeps a single line and does not introduce extra columns.
    assert "weird\\|id" in md
    assert "contains \\| pipe and newline" in md


def test_non_technical_summary_grades_efficient():
    trial = _trial(tpi=1.0, constraint_adherence=1.0, semantic_similarity=1.0,
                   target_tokens=5, control_tokens=5)
    summary = AuditReporter("t", "c", [trial]).generate_non_technical_summary()
    assert "Highly Efficient" in summary
