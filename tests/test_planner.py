from cs2_highlight_agent.beat import fixed_bpm_beats
from cs2_highlight_agent.models import Event
from cs2_highlight_agent.planner import plan_clips, score_event


def make_event(time, **raw):
    data = {"player": "my_player", "type": "kill", **raw}
    return Event(time=time, player="my_player", type="kill", raw=data)


def test_headshot_scores_higher_than_bodyshot():
    assert score_event(make_event(10, headshot=True)) > score_event(make_event(10))


def test_plan_aligns_impact_to_available_beat():
    events = [make_event(10)]
    beats = fixed_bpm_beats(120, 20)

    clips = plan_clips(events, beats=beats, target_duration=10)

    assert len(clips) == 1
    assert clips[0].impact_at == clips[0].beat_time
    assert clips[0].source_start == 9.0


def test_plan_skips_overlapping_source_windows():
    events = [make_event(10), make_event(10.5), make_event(15)]
    beats = fixed_bpm_beats(120, 20)

    clips = plan_clips(events, beats=beats, target_duration=20)

    assert [clip.event.time for clip in clips] == [10, 15]
