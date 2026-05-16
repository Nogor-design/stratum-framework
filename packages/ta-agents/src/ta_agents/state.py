from __future__ import annotations
from typing import Annotated, List, Optional, TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    todos: List[str]
    current_task: Optional[str]
    instrument: Optional[str]
    timeframe: Optional[str]
    run_id: Optional[str]
    artifacts: List[str]
    status: str
