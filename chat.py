import argparse
import sys

import anthropic

MODEL = "claude-opus-4-6"


class Agent:
    def __init__(self, client: anthropic.Anthropic, verbose: bool = False):
        self.client = client
        self.verbose = verbose

    def run(self):
        conversation = []

        if self.verbose:
            print("Starting chat session", file=sys.stderr)
        print("Chat with Claude (use 'ctrl-c' to quit)")

        while True:
            print("\033[94mYou\033[0m: ", end="", flush=True)
            try:
                user_input = input()
            except (EOFError, KeyboardInterrupt):
                if self.verbose:
                    print("\nUser input ended, exiting chat loop", file=sys.stderr)
                break

            if not user_input:
                if self.verbose:
                    print("Skipping empty message", file=sys.stderr)
                continue

            if self.verbose:
                print(f"User input received: {user_input!r}", file=sys.stderr)

            conversation.append({"role": "user", "content": user_input})

            if self.verbose:
                print(f"Sending message to Claude, conversation length: {len(conversation)}", file=sys.stderr)

            message = self.run_inference(conversation)
            conversation.append({"role": "assistant", "content": message.content})

            if self.verbose:
                print(f"Received response from Claude with {len(message.content)} content blocks", file=sys.stderr)

            for block in message.content:
                if block.type == "text":
                    print(f"\033[93mClaude\033[0m: {block.text}")

        if self.verbose:
            print("Chat session ended", file=sys.stderr)

    def run_inference(self, conversation: list) -> anthropic.types.Message:
        if self.verbose:
            print(f"Making API call to Claude with model: {MODEL}", file=sys.stderr)

        message = self.client.messages.create(
            model=MODEL,
            max_tokens=1024,
            messages=conversation,
        )

        if self.verbose:
            print("API call successful, response received", file=sys.stderr)

        return message


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verbose", action="store_true", help="enable verbose logging")
    args = parser.parse_args()

    client = anthropic.Anthropic()
    if args.verbose:
        print("Anthropic client initialized", file=sys.stderr)

    agent = Agent(client, verbose=args.verbose)
    agent.run()


if __name__ == "__main__":
    main()
