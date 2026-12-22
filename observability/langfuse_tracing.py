"""Langfuse client and the traced Jev call."""
import config  # noqa: F401  (loads .env before Langfuse starts)
from langfuse import get_client

from jev import ask_jev

langfuse = get_client()

def guardrail(name, state, questions):
    """One Jev call, shown in Langfuse as a guardrail step with its input and the probabilities it returned."""
    with langfuse.start_as_current_observation(as_type="guardrail", name=name, input=state) as step:
        scores = ask_jev(state, questions)
        step.update(output=scores)
    return scores
