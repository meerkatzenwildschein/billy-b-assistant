"""Timeout tail flaps must not let motor noise pause the idle timeout."""

import pytest
from conftest import definitions


def guard_seconds():
    ns = {'TAIL_FLAP_MIC_GUARD_EXTRA_SECONDS': 0.6}
    return definitions(
        'application/core/session/mic_manager_wrapper.py',
        ['tail_flap_mic_guard_seconds'],
        ns,
    ).tail_flap_mic_guard_seconds


@pytest.mark.parametrize(
    ('tail_duration', 'expected'),
    [
        (0.2, 0.8),
        (0.28, 0.88),
        (0.35, 0.95),
    ],
)
def test_guard_covers_the_whole_flap_plus_microphone_decay(tail_duration, expected):
    assert guard_seconds()(tail_duration) == pytest.approx(expected)


@pytest.mark.parametrize('tail_duration', [None, '', 'bad', -1, 100])
def test_guard_keeps_a_sane_range_for_bad_mood_values(tail_duration):
    value = guard_seconds()(tail_duration)
    assert 0.65 <= value <= 1.6
