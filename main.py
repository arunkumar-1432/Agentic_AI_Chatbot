from core.orchestrator import ChatbotOrchestrator


def show_help():
    """Display available chatbot commands."""
    print("\nAvailable Commands:")
    print("  help     - Display available commands")
    print("  history  - Display conversation history")
    print("  clear    - Clear conversation history")
    print("  exit     - Close the chatbot")


def display_history(chatbot):
    """Display saved conversation history."""
    history = chatbot.get_history()

    if not history:
        print("\nNo conversation history found.")
        return

    print("\nConversation History:")

    for message in history:
        role = message["role"].capitalize()
        content = message["content"]
        print(f"{role}: {content}")


def main():
    """Start the interactive chatbot."""

    try:
        chatbot = ChatbotOrchestrator()

        print("=" * 50)
        print("       Welcome to Agentic AI Chatbot")
        print("=" * 50)

        print(f"AI Enabled: {chatbot.ai_enabled}")
        print("Type 'help' to see available commands.")
        print("Type 'exit' to close the chatbot.")

        while True:
            user_input = input("\nYou: ").strip()

            if not user_input:
                continue

            command = user_input.lower()

            if command == "exit":
                print("\nChatbot: Goodbye! Have a great day.")
                break

            elif command == "help":
                show_help()

            elif command == "history":
                display_history(chatbot)

            elif command == "clear":
                chatbot.clear_memory()
                print("\nChatbot: Conversation history cleared.")

            else:
                response = chatbot.run(user_input)
                print(f"\nChatbot: {response}")

    except KeyboardInterrupt:
        print("\n\nChatbot stopped by user.")

    except Exception as exc:
        print(f"\nApplication Error: {exc}")


if __name__ == "__main__":
    main()
