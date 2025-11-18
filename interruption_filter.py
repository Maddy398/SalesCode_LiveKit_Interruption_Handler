import re
from typing import List

class InterruptionFilter:
    """Decides whether an ASR transcription should be ignored, treated as speech,
    or considered an interruption to the agent's TTS.

    Decisions returned:
      - 'ignore_noise'   : ASR confidence below threshold -> ignore as noise
      - 'ignore_filler'  : Agent speaking + transcription contains only filler words
      - 'interrupt_now'  : Agent speaking + transcription contains a command or real speech
      - 'speech_start'   : Agent not speaking -> forward as valid user speech
    """

    def __init__(self,
                 ignored_words: List[str] = None,
                 command_keywords: List[str] = None,
                 confidence_threshold: float = 0.5):
        if ignored_words is None:
            ignored_words = ['uh', 'umm', 'hmm', 'haan']
        if command_keywords is None:
            command_keywords = ['stop', 'wait', 'hold', 'pause', 'no']

        self.ignored_words = set(w.lower() for w in ignored_words)
        self.command_keywords = set(w.lower() for w in command_keywords)
        self.confidence_threshold = float(confidence_threshold)

    def normalize(self, text: str):
        if not text:
            return []
        text_norm = text.lower().strip()
        tokens = re.findall(r"\w+", text_norm)
        return tokens

    def process_asr(self, text: str, confidence: float, agent_is_speaking: bool) -> str:
        """Process ASR event and return decision string."""
        tokens = self.normalize(text)

        # 1. low confidence considered noise
        if confidence is None or confidence < self.confidence_threshold:
            return 'ignore_noise'

        # 2. when agent is speaking
        if agent_is_speaking:
            # If any token matches command keywords -> immediate interrupt
            for t in tokens:
                if t in self.command_keywords:
                    return 'interrupt_now'

            # If tokens is empty -> ignore (could be silence or punctuation)
            if not tokens:
                return 'ignore_noise'

            # If all tokens are in ignored_words -> filler-only
            if all(t in self.ignored_words for t in tokens):
                return 'ignore_filler'

            # Mixed or other speech -> treat as interruption
            return 'interrupt_now'

        # 3. agent not speaking -> everything is valid speech_start
        return 'speech_start'
