import pytest # pyright: ignore[reportMissingImports]
from interruption_filter import InterruptionFilter

@pytest.fixture
def filt():
    return InterruptionFilter(
        ignored_words=['uh','umm','hmm','haan'],
        command_keywords=['stop','wait','pause','hold','no'],
        confidence_threshold=0.5
    )

def test_ignore_filler_while_speaking(filt):
    assert filt.process_asr('uh', 0.9, True) == 'ignore_filler'
    assert filt.process_asr('umm', 0.8, True) == 'ignore_filler'
    assert filt.process_asr('hmm', 0.7, True) == 'ignore_filler'

def test_interrupt_on_command_while_speaking(filt):
    assert filt.process_asr('stop', 0.9, True) == 'interrupt_now'
    assert filt.process_asr('umm stop', 0.9, True) == 'interrupt_now'
    assert filt.process_asr('no not that', 0.9, True) == 'interrupt_now'

def test_noise_low_confidence(filt):
    assert filt.process_asr('hmm yeah', 0.2, True) == 'ignore_noise'
    assert filt.process_asr('', 0.1, True) == 'ignore_noise'

def test_speech_start_when_agent_quiet(filt):
    assert filt.process_asr('umm', 0.95, False) == 'speech_start'
    assert filt.process_asr('hello there', 0.95, False) == 'speech_start'
