# SalesCode AI — LiveKit Interruption Handler (Sample Implementation)

This repository contains a small, self-contained Python example demonstrating a non-invasive
interruption filter layer for LiveKit-style agents. It shows how to ignore filler words while the agent
is speaking, but treat them as valid speech when the agent is quiet. It also immediately stops the agent
for genuine user interruption commands.

## Files
- `interruption_filter.py` : Core decision logic for ASR events.
- `agent_event_handler.py`: Demonstration of integrating the filter into an agent event loop.
- `main.py`               : Simple entrypoint to run the demo scenario.
- `.env.example`          : Example runtime configuration for ignored words and commands.
- `requirements.txt`      : Test dependency.
- `tests/test_interruption_filter.py` : Unit tests for the filter logic.

## How to run the demo
```bash
python main.py
```

## How to run tests
```bash
pip install -r requirements.txt
pytest -q
```
