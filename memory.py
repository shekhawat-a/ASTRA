chat_history = []
MAX = 10

def add_to_memory(role, command):
    chat_history.append({
        'role': role,
        'content': command
    })

    while len(chat_history) > MAX * 2:
        chat_history.pop(0)  # drop the oldest message first

def get_history():
    return list(chat_history)  # copy, so callers can't mutate our state

def clear_history():
    chat_history.clear()