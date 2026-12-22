"""The Groq model behind the agent."""
import config  # noqa: F401  (loads .env for the API key)
from langchain_groq import ChatGroq

MODEL = ChatGroq(model="openai/gpt-oss-120b", temperature=0, max_retries=6,   # waits and retries on rate limits
                 name="decide-next-step")                                       # the step name in Langfuse
