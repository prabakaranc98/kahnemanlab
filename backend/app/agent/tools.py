"""
Research-specific Agno tool definitions.
Add tools here and register them in TOOL_REGISTRY.
"""
from typing import Any

# TOOL_REGISTRY maps tool name strings (used in AgentConfig.enabled_tools)
# to Agno tool instances or callables.
# Add new tools by defining them and inserting into this dict.
TOOL_REGISTRY: dict[str, Any] = {}
