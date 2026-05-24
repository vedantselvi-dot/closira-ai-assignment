import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


BASE_DIR = Path(__file__).resolve().parent
SOP_PATH = BASE_DIR / "data" / "sop.json"


def load_sop():
    with SOP_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def build_system_prompt(sop):
    return f"""
You are a Python CLI sales support chatbot for {sop["company"]["name"]}.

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
{json.dumps(sop, indent=2)}
""".strip()


def ask_openai(client, messages, model):
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.2,
    )
    return response.choices[0].message.content.strip()


def build_summary(client, system_prompt, conversation, model):
    summary_messages = [
        {"role": "system", "content": system_prompt},
        *conversation,
        {
            "role": "user",
            "content": (
                "Create the final conversation summary now. "
                "Use only facts from this conversation and the SOP. "
                "Include whether escalation is needed and why."
            ),
        },
    ]
    return ask_openai(client, summary_messages, model)


def main():
    load_dotenv()

    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError(
            "OPENAI_API_KEY is missing. Add it to your environment or a .env file."
        )

    sop = load_sop()
    client = OpenAI()
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    system_prompt = build_system_prompt(sop)
    conversation = []

    print(f"{sop['company']['name']} CLI Chatbot")
    print("Type 'exit', 'quit', or 'summary' to end the chat.\n")

    while True:
        user_input = input("You: ").strip()

        if not user_input:
            continue

        if user_input.lower() in {"exit", "quit", "summary"}:
            print("\nConversation Summary:")
            print(build_summary(client, system_prompt, conversation, model))
            break

        conversation.append({"role": "user", "content": user_input})

        messages = [
            {"role": "system", "content": system_prompt},
            *conversation,
        ]
        assistant_reply = ask_openai(client, messages, model)
        conversation.append({"role": "assistant", "content": assistant_reply})

        print(f"\nBot: {assistant_reply}\n")


if __name__ == "__main__":
    main()
