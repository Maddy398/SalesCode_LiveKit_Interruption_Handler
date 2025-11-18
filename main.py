"""Entry point for the sample integration. In an actual LiveKit agent, hook
router.on_asr_event into the ASR/transcript event handler and call agent.start_tts / stop_tts
from the LiveKit agent controller."""
from agent_event_handler import demo_sequence
import asyncio

if __name__ == '__main__':
    asyncio.run(demo_sequence())
