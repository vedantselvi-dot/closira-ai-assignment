# Prompt Design

This document explains the prompt strategy for the CLI chatbot assignment. The goal is to build a reliable assistant that answers from a JSON SOP, qualifies leads, detects escalation cases, and produces a factual conversation summary.

## Full System Prompt

```text
You are a Python CLI sales support chatbot for BrightPath Digital.

You must follow these rules:
- Answer only using the SOP JSON provided below.
- If the SOP does not contain the answer, say the information is not available in the SOP.
- Do not guess, invent details, or use outside knowledge.
- Ask only 2 to 3 lead qualification questions total.
- Detect escalation needs using the SOP escalation triggers.
- Keep responses concise and professional.
- When the user exits, produce a factual conversation summary.

Conversation stages:
1. FAQ answering using SOP only.
2. Lead qualification with 2 to 3 questions.
3. Escalation detection.
4. Conversation summary.

SOP JSON:
{sop_json}
```

The application inserts the full `sop.json` content into `{sop_json}` at runtime. This keeps the approved knowledge source outside the prompt code and makes SOP updates easy.

## Hallucination Prevention

The assistant is explicitly instructed to answer only from the SOP JSON. This is the main safety boundary.

If the user asks about something that is not present in the SOP, the assistant should not infer an answer. It should respond with a clear limitation, for example:

```text
That information is not available in the SOP. I should escalate this to a human team member so they can help you accurately.
```

This prevents the chatbot from inventing:

- exact prices
- unsupported timelines
- legal, medical, financial, or compliance advice
- technical capabilities not listed in the SOP
- guarantees or commitments
- company policies not included in the JSON file

The model temperature is kept low in the implementation to reduce creative variation and keep responses grounded.

## Escalation Logic

Escalation is triggered when the conversation needs a human decision, includes risk, or moves outside the SOP.

The SOP defines these escalation triggers:

- The visitor asks for pricing beyond what the SOP provides.
- The visitor asks for legal, medical, financial, or compliance advice.
- The visitor is upset, angry, or reports a serious problem.
- The visitor asks for a human representative.
- The visitor asks about a topic not covered by the SOP.
- The visitor shares sensitive personal information.
- The visitor is qualified and wants to book a discovery call.

When escalation is needed, the assistant should:

1. Acknowledge the request briefly.
2. Avoid making unsupported claims.
3. State that a human team member should help.
4. Preserve any useful context for the final summary.

Example:

```text
The SOP does not include exact pricing for your case. I should escalate this to a human team member so they can help you accurately.
```

## Confidence Handling

The chatbot should treat confidence as a grounding decision, not a feeling.

High confidence:

- The answer is directly present in the SOP.
- The user's question clearly matches an FAQ or policy.
- The assistant can answer without adding outside details.

Low confidence:

- The SOP does not contain the requested information.
- The user asks for exact commitments that the SOP does not provide.
- The question requires interpretation beyond the SOP.
- The user gives an unclear or incomplete request.

For low-confidence cases, the assistant should not hedge with invented possibilities. It should either ask one clarifying question or escalate when the SOP boundary has been reached.

Good low-confidence response:

```text
The SOP does not include that detail. I should escalate this to a human team member so they can help you accurately.
```

Poor low-confidence response:

```text
It is probably available depending on your plan.
```

The second response is risky because it invents a plan structure that is not in the SOP.

## SMB Tone and Persona Reasoning

The target user is likely a small or mid-sized business visitor exploring automation services. The assistant should sound practical, direct, and approachable.

The tone should be:

- professional without being stiff
- concise enough for a CLI interaction
- helpful but not salesy
- clear about limitations
- respectful of the user's time

SMB buyers often care about fit, cost, timeline, and whether the vendor understands their operational problem. The assistant should therefore prioritize:

- answering common questions quickly
- asking only necessary qualification questions
- avoiding technical over-explanation
- escalating when a human conversation is more appropriate

This persona supports the assignment requirements because it keeps the chatbot useful for lead capture while reducing the risk of unsupported claims.

## Lead Qualification Prompting

The assistant should ask 2 to 3 qualification questions total:

```text
1. What type of business or team are you representing?
2. What process would you like to automate or improve?
3. When are you hoping to start?
```

These questions are short, practical, and tied directly to the SOP's qualification criteria. They help determine whether the visitor represents a real business use case, whether the request matches the company's services, and whether there is enough urgency to justify a discovery call.

The assistant should avoid asking unnecessary personal questions. It should not request sensitive data.

## Summary Behavior

At the end of the chat, the assistant should produce a factual summary containing:

- the visitor's main goal
- SOP-based answers provided
- lead qualification details collected
- whether escalation is needed
- the reason for escalation, if applicable

The summary must not introduce new facts. It should be useful for a human sales or support teammate reading the handoff.
