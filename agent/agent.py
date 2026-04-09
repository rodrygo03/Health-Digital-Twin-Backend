import json
import anthropic

from schemas        import AgentRequest, AgentResponse, DeterministicOutput
from tools          import TOOL_DEFINITIONS
from deterministic  import run_deterministic_model
from session        import SessionManager
from prompts        import SYSTEM_PROMPT

client = anthropic.AsyncAnthropic()

class Agent:
    def __init__(self, sessions: SessionManager):
        self.sessions = sessions

    async def run(self, req: AgentRequest) -> AgentResponse:
        history = await self.sessions.load(req.session_id)

        # Append current turn — inject watch data as structured context
        user_content = self._format_user_turn(req)
        history.append({"role": "user", "content": user_content})

        # Agentic loop — handles tool calls until a final text response
        state_snapshot = None
        while True:
            resp = await client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=1024,
                system=SYSTEM_PROMPT,
                tools=TOOL_DEFINITIONS,
                messages=history,
            )

            if resp.stop_reason == "end_turn":
                # Final text response — exit loop
                reply = next(b.text for b in resp.content if b.type == "text")
                history.append({"role": "assistant", "content": resp.content})
                await self.sessions.save(req.session_id, history)
                return AgentResponse(
                    session_id=req.session_id,
                    message=reply,
                    state_snapshot=state_snapshot,
                    confidence=state_snapshot.state.confidence if state_snapshot else None,
                )

            if resp.stop_reason == "tool_use":
                # Process every tool call in this response
                history.append({"role": "assistant", "content": resp.content})
                tool_results = []

                for block in resp.content:
                    if block.type != "tool_use":
                        continue

                    if block.name == "query_deterministic_model":
                        det_output: DeterministicOutput = \
                            await run_deterministic_model(
                                req.user_id,
                                req.watch_data,
                                block.input,   # args chosen by the LLM
                            )
                        state_snapshot = det_output
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": det_output.model_dump_json(),
                        })

                history.append({"role": "user", "content": tool_results})
                # Loop again — LLM will now reason over tool results

    def _format_user_turn(self, req: AgentRequest) -> str:
        return (
            f"User message: {req.message}\n\n"
            f"Watch data (recorded {req.watch_data.recorded_at.isoformat()}):\n"
            f"{req.watch_data.model_dump_json(indent=2)}"
        )
