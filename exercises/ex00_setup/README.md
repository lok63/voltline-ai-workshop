# Exercise 00: Setup and your first traced call

**Goal:** make sure everything works and see your first trace in Langfuse.

## Tasks

1. Follow the setup in the [root README](../../README.md): create your own Langfuse project, fill in
   `.env`, and run `make check` until it's all green.
2. Read `voltline/models.py`. All model access goes through `get_model()`, which
   always uses Claude Haiku.
3. Implement `ask()` in `hello.py`: send `SYSTEM_PROMPT` plus the question to the model and
   return the answer **as a plain string**. Pass `config` to the invoke call.
4. Run it:
   ```bash
   uv run python -m exercises.ex00_setup.hello "What does Voltline sell?"
   ```
5. Open Langfuse, find the trace (session `ex00`) and look at: input messages, output,
   token usage, latency, cost.
6. `make test-live ex=00`

## Questions to answer for yourself

- What does `config` carry, and why does passing it make the trace appear?
- Ask a short and a long question, and compare them in Langfuse: latency, tokens, cost.
