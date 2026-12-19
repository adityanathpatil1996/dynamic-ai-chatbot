
import sys

from google.genai import types

from chatbot.context_window import ContextWindow

try:
    from config.gemini_client import client, GEMINI_MODEL

except ValueError as error:
    print(f"Configuration Error: {error}")
    sys.exit(1)


def get_positive_integer(prompt, default):

    while True:
        value = input(f"{prompt} (default: {default}): ").strip()

        if not value:
            return default

        try:
            number = int(value)

            if number > 0:
                return number

        except ValueError:
            pass

        print("Please enter a positive integer.")


def get_temperature():

    while True:
        value = input("Temperature (default: 1.0): ").strip()

        if not value:
            return 1.0

        try:
            temperature = float(value)

            if 0 <= temperature <= 2:
                return temperature

        except ValueError:
            pass

        print("Enter a number between 0 and 2.")


def show_help():

    print("""
Available Commands:

/clear  - Clear conversation history
/help   - Display available commands
/exit   - Exit chatbot
""")


def main():

    print("=== Dynamic AI Chatbot ===")

    system_instruction = input(
        "Enter system instruction (press Enter for default): "
    ).strip()

    if not system_instruction:
        system_instruction = "You are a helpful assistant."

    max_exchanges = get_positive_integer(
        "Maximum conversation exchanges", 5
    )

    max_output_tokens = get_positive_integer(
        "Maximum output tokens", 2048
    )

    temperature = get_temperature()

    context = ContextWindow(max_exchanges=max_exchanges)

    generation_config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        temperature=temperature,
        max_output_tokens=max_output_tokens
    )

    print("\nChatbot ready! Type /help for commands.\n")

    while True:

        user_input = input("You: ").strip()

        if not user_input:
            print("Please enter a message.")
            continue

        command = user_input.lower()

        if command == "/exit":
            print("Goodbye!")
            break

        elif command == "/help":
            show_help()
            continue

        elif command == "/clear":
            context.clear()
            print("Conversation history cleared.")
            continue

        context.add_user_message(user_input)

        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=context.get_context(),
                config=generation_config
            )

        except Exception as error:
            print(f"API Error: {error}")
            context.remove_latest_user_message()
            continue

        if not response.text or not response.text.strip():
            print("Gemini returned an empty response.")
            context.remove_latest_user_message()
            continue

        context.add_model_message(response.text)

        print(f"\nGemini: {response.text}\n")


if __name__ == "__main__":
    main()
