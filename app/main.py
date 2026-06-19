import sys


def main():
    builtin_commands = ["exit", "echo", "type"]
    while True:
        sys.stdout.write("$ ")
        sys.stdout.flush()
        command = input()
        parts = command.split()
        if not parts:
            continue
        cmd, args = parts[0], parts[1:]
        if cmd == "exit":
            break
        elif cmd == "echo":
            print(" ".join(args))
        elif cmd == "type":
            target = args[0] if args else ""
            if target in builtin_commands:
                print(f"{target} is a shell builtin")
            else:
                print(f"{target}: not found")
        else:
            print(f"{command}: command not found")


if __name__ == "__main__":
    main()