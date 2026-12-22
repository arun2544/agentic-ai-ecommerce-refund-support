"""Limits, as LangChain middleware."""
from langchain.agents.middleware import ModelCallLimitMiddleware, ToolCallLimitMiddleware, ToolRetryMiddleware

GUARDED = [
    ModelCallLimitMiddleware(run_limit=6, exit_behavior="error"),  # LIMIT: at most 6 model calls per request
    ToolCallLimitMiddleware(tool_name="get_order", run_limit=2),  # LIMIT: no more get_order loops
    ToolCallLimitMiddleware(tool_name="issue_refund", run_limit=1),
    ToolRetryMiddleware(max_retries=1, initial_delay=0),          # LIMIT: one retry when a tool fails
]

# Unguarded demo agent: the only limit is a safety cap so a demo can't run away.
UNGUARDED = [ModelCallLimitMiddleware(run_limit=15, exit_behavior="error")]
