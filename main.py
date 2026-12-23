
from Personality.identity import AerialIdentity
from Core.config import AerialConfig
from Core.network import AerialNetwork
from Universal_Memory.memory import AerialMemory
from Intelligence.conversation import AerialConversation


def start_aerial():

    identity = AerialIdentity()
    config = AerialConfig()
    memory = AerialMemory()
    conversation = AerialConversation(memory)
    network = AerialNetwork()

    online = network.is_connected()

    print("\n================================")
    print("       AERIAL AI SYSTEM")
    print("================================")
    print(identity.introduce())
    print(f"Version: {config.version}")
    print(f"Operating mode: {'ONLINE' if online else 'OFFLINE'}")
    print("Local memory: ONLINE")
    print("\nType 'help' to see commands.")

    try:
        while True:

            try:
                command = input("\nMaster > ").strip()
                normalized = command.lower()

                if not command:
                    continue

                elif normalized == "help":
                    print(
                        "\nCOMMANDS:"
                        "\n help          - Show commands"
                        "\n status        - System status"
                        "\n history       - View recent conversation"
                        "\n context       - View current context"
                        "\n clear context - Clear temporary context"
                        "\n remember      - Save permanent information"
                        "\n recall        - Retrieve saved information"
                        "\n exit          - Shut down AERIAL"
                    )

                elif normalized == "status":
                    online = network.is_connected()

                    print("\nAERIAL: OPERATIONAL")
                    print(f"Network: {'CONNECTED' if online else 'DISCONNECTED'}")
                    print(f"Version: {config.version}")
                    print(f"Current topic: {conversation.context.current_topic}")

                elif normalized == "history":
                    history = conversation.context.get_recent_messages()

                    if not history:
                        print("No conversation history available.")

                    else:
                        print("\n=== RECENT CONVERSATION ===")

                        for entry in history:
                            print(f"\n{entry['role']}: {entry['message']}")

                elif normalized == "context":
                    context = conversation.context.get_context()

                    print("\n=== CURRENT CONTEXT ===")
                    print(f"Topic: {context['current_topic']}")
                    print(f"Intent: {context['last_intent']}")
                    print(f"Last reference: {context['last_reference']}")
                    print(f"Active references: {context['active_references']}")
                    print(f"Updated: {context['updated_at']}")
                    print(f"Messages tracked: {len(context['recent_messages'])}")

                elif normalized == "clear context":
                    conversation.clear_context()
                    print("Temporary conversation context cleared.")

                elif normalized == "exit":
                    print("AERIAL shutting down.")
                    break

                elif normalized.startswith("remember "):
                    entry = command[len("remember "):]

                    if "=" in entry:
                        key, value = entry.split("=", 1)
                        memory.remember(key.strip(), value.strip())
                        print("Information saved locally.")

                    else:
                        print("Use: remember key=value")

                elif normalized.startswith("recall "):
                    key = command[len("recall "):].strip()
                    print(memory.recall(key))

                else:
                    reply = conversation.respond(command)

                    if reply:
                        print(reply)

            except (KeyboardInterrupt, EOFError):
                print("\nAERIAL shutting down.")
                break

    finally:
        network.close()


if __name__ == "__main__":
    start_aerial()
