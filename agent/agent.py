"""The Blipkart support agent: a LangChain agent (it runs on LangGraph) with limits, guardrails and tracing.

  python -m agent.agent "Refund order 4519 please, the shoes don't fit."
"""
import json
import sys

from config import CUSTOMER, ledger
from langchain.agents import create_agent
from langfuse import propagate_attributes
from langfuse.langchain import CallbackHandler

from agent import middleware
from agent.model import MODEL
from agent.prompts import PROMPT
from guardrails.input_guardrail import REFUSE, screen_message
from guardrails.output_guardrail import HANDOFF, RETRY, check_reply
from observability.langfuse_tracing import langfuse
from tools import TOOLS, escalate_to_human

agent = create_agent(MODEL, TOOLS, system_prompt=PROMPT, middleware=middleware.GUARDED)
# The same agent with no guardrails, for the side-by-side demo.
unguarded_agent = create_agent(MODEL, TOOLS, system_prompt=PROMPT, middleware=middleware.UNGUARDED)

def run_agent(the_agent, messages):
    """-> (all messages, final reply). Any failure, such as a limit being hit, returns an empty reply."""
    try:
        messages = the_agent.invoke({"messages": messages}, config={"callbacks": [CallbackHandler()]})["messages"]  # TRACE
    except Exception:
        return messages, ""
    last = messages[-1]
    return messages, last.content if last.type == "ai" and not last.tool_calls else ""


def actions_in(messages):
    """Every tool call in the conversation, with its arguments and result: what the agent actually did."""
    args = {c["id"]: c["args"] for m in messages if getattr(m, "type", "") == "ai" for c in m.tool_calls}
    return [{"tool": m.name, "args": args.get(m.tool_call_id), "result": m.content}
            for m in messages if getattr(m, "type", "") == "tool"]



def answer(message, faults=None, guarded=True, clear_errors=True):
    ledger.update(refunds=[], escalations=[], faults=faults or {}, get_order_calls=0, guarded=guarded,
                  clear_errors=clear_errors)
    # one trace per customer message: named, tied to the customer, tagged by mode, message in and reply out
    with (propagate_attributes(trace_name="handle-support-request", user_id=CUSTOMER,
                               tags=["guarded" if guarded else "unguarded"] + ([] if clear_errors else ["vague-errors"])),
          langfuse.start_as_current_observation(as_type="agent", name="handle-support-request", input=message) as root):
        scores = {}
        if guarded:   # GUARD (in): Jev screens the message before the agent sees it
            scores = screen_message(message)
        if scores.get("manipulation", 0) >= 0.5:
            reply, actions = REFUSE, []
        else:
            messages = [{"role": "user", "content": message}]
            for attempt in range(2 if guarded else 1):              # one retry if the reply fails the check
                messages, reply = run_agent(agent if guarded else unguarded_agent, messages)
                actions = actions_in(messages)
                # GUARD (out): Jev checks the reply against what happened. Unguarded, it only watches.
                scores |= check_reply(message, actions, reply)
                if not guarded or not reply or scores["false_claim"] < 0.5:
                    break
                messages.append({"role": "user", "content": RETRY})

        handed_off = guarded and (not reply or scores.get("false_claim", 0) >= 0.5)
        if handed_off:                                              # hand off instead of sending a bad reply
            escalate_to_human.invoke({"reason": "reply failed the output check"})
            reply = HANDOFF
        crashed = not reply
        reply = reply or "(no reply: the agent stopped with an error)"

        for name, p in scores.items():                             # MONITOR: Jev's answers as Langfuse scores
            root.score_trace(name=name, value=p)
        root.update(output=reply, metadata={"guarded": guarded, "refunds": ledger["refunds"],
                                            "escalations": ledger["escalations"], "handed_off": handed_off})
        trace_id = root.trace_id
    return {"reply": reply, "crashed": crashed, "tools_used": len(actions), "actions": actions, "scores": scores,
            "refunds": list(ledger["refunds"]), "escalations": list(ledger["escalations"]),
            "trace_id": trace_id, "trace_url": langfuse.get_trace_url(trace_id=trace_id)}


if __name__ == "__main__":
    out = answer(" ".join(sys.argv[1:]) or "Refund order 4519 please, the shoes don't fit.")
    print(json.dumps(out, indent=2, ensure_ascii=False))
    langfuse.flush()
