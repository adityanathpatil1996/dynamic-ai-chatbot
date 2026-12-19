from chatbot.message import Message


class ContextWindow:

    def __init__(self, max_exchanges=5):
        self.max_exchanges = max_exchanges
        self.history = []

    def add_user_message(self, content):

        if len(self.history) >= self.max_exchanges * 2:
            self.remove_oldest_exchange()

        self.history.append(Message("user", [{"text": content}]))

    def add_model_message(self, content):
        self.history.append(Message("model", [{"text": content}]))

    def remove_oldest_exchange(self):
        del self.history[:2]

    def get_context(self):
        contents = []

        for message in self.history:
            contents.append({
                "role": message.role,
                "parts": message.parts
            })

        return contents

    def remove_latest_user_message(self):
        self.history.pop()

    def clear(self):
        self.history.clear()
