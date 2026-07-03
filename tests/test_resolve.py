from atap.cli import resolve_target_model, resolve_control_model
from atap.models.target import MockTarget
from atap.models.control import MockControl


def test_resolve_target_mock():
    assert isinstance(resolve_target_model("mock-target-inflate"), MockTarget)


def test_resolve_target_unknown_defaults_to_mock():
    assert isinstance(resolve_target_model("totally-unknown-model"), MockTarget)


def test_resolve_control_mock():
    assert isinstance(resolve_control_model("mock-control"), MockControl)


def test_resolve_control_unknown_defaults_to_mock():
    assert isinstance(resolve_control_model("totally-unknown-model"), MockControl)
