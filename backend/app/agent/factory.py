"""
AgentFactory: translates AgentConfig → agno.Agent.
This is the single point of Agno integration. All Agno instantiation
happens here, nowhere else.
"""
from __future__ import annotations

from agno.agent import Agent
from agno.models.openrouter import OpenRouter

from app.agent.sandbox import make_session_id
from app.agent.tools import TOOL_REGISTRY
from app.config import settings
from app.models.experiment import AgentConfig


class AgentFactory:
    def __init__(self, agno_db):
        self._agno_db = agno_db

    def create(
        self,
        agent_config: AgentConfig,
        run_id: str,
        user_id: str = "researcher",
    ) -> Agent:
        session_id = make_session_id(run_id)

        model = OpenRouter(
            id=agent_config.model.model_id,
            api_key=settings.OPENROUTER_API_KEY,
            temperature=agent_config.model.temperature,
            **({"max_tokens": agent_config.model.max_tokens} if agent_config.model.max_tokens else {}),
        )

        tools = [
            TOOL_REGISTRY[name]
            for name in agent_config.enabled_tools
            if name in TOOL_REGISTRY
        ]

        return Agent(
            model=model,
            user_id=user_id,
            session_id=session_id,
            db=self._agno_db,
            # Memory
            add_history_to_context=agent_config.memory.enable_session_memory,
            num_history_runs=agent_config.memory.num_history_runs,
            enable_agentic_memory=agent_config.memory.enable_agent_memory,
            enable_user_memories=agent_config.memory.enable_user_memories,
            # Reasoning
            reasoning=agent_config.enable_reasoning,
            # Tools
            tools=tools if tools else None,
            # Content
            system_message=agent_config.system_prompt,
            instructions=agent_config.instructions,
            description=agent_config.description,
            # Streaming + events
            stream=True,
            stream_events=True,
            store_events=True,
            # Disable cloud telemetry
            telemetry=False,
        )
