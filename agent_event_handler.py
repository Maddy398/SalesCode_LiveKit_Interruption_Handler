import asyncio
import logging
from interruption_filter import InterruptionFilter

log = logging.getLogger("agent_event_handler")
logging.basicConfig(level=logging.INFO)

class MockAgent:
    """A small mock agent to demonstrate integration points with LiveKit-like event loop.
    Replace or adapt these methods with actual LiveKit agent SDK calls in production."""
    def __init__(self):
        self._tts_active = False

    def tts_is_active(self):
        return self._tts_active

    async def start_tts(self, text: str):
        self._tts_active = True
        log.info(f"TTS start: {text}")
        # simulate speaking
        await asyncio.sleep(min(3, len(text) * 0.01))
        self._tts_active = False
        log.info("TTS finished")

    async def stop_tts(self):
        if self._tts_active:
            log.info("TTS stopped by user interruption")
        self._tts_active = False

    async def handle_user_input(self, text: str):
        log.info(f"Handling user input (forwarded): {text}")

class AgentEventRouter:
    def __init__(self, agent: MockAgent, filter: InterruptionFilter):
        self.agent = agent
        self.filter = filter

    async def on_asr_event(self, text: str, confidence: float):
        decision = self.filter.process_asr(text, confidence, self.agent.tts_is_active())
        if decision == 'ignore_filler':
            log.info(f"Ignored filler while speaking: '{text}'")
            return
        if decision == 'ignore_noise':
            log.info(f"Ignored low-confidence/noise: '{text}' (conf={confidence})")
            return
        if decision == 'interrupt_now':
            log.info(f"Interruption detected: '{text}'")
            await self.agent.stop_tts()
            # optionally route to NLU or handle command
            return
        if decision == 'speech_start':
            log.info(f"User started speaking while agent quiet: '{text}'")
            await self.agent.handle_user_input(text)

# Small demo runner
async def demo_sequence():
    agent = MockAgent()
    filt = InterruptionFilter()
    router = AgentEventRouter(agent, filt)

    # Agent starts speaking
    await asyncio.gather(
        agent.start_tts("Hello! Let me explain how this feature works."),
        simulate_user_during_agent(router)
    )

async def simulate_user_during_agent(router: AgentEventRouter):
    # user says filler -> should be ignored
    await asyncio.sleep(0.3)
    await router.on_asr_event("uh", 0.95)
    # user says mixed -> should interrupt (contains stop)
    await asyncio.sleep(0.1)
    await router.on_asr_event("umm okay stop", 0.9)
    # background low confidence -> ignored
    await asyncio.sleep(0.1)
    await router.on_asr_event("hmm yeah", 0.3)

if __name__ == '__main__':
    asyncio.run(demo_sequence())
