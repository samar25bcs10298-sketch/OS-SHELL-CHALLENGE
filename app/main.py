import sys
import os
import subprocess


def parse_args(command):
    args = []
    current = ""
    in_single_quote = False

    for char in command:
        if char == "'" and not in_single_quote:
            in_single_quote = True
        elif char == "'" and in_single_quote:
            in_single_quote = False
        elif char == " " and not in_single_quote:
            if current:
                args.append(current)
                current = ""
        else:
            current += char

    if current:
        args.append(current)

    return args


def main():
    while True:
        sys.stdout.write("$ ")
        sys.stdout.flush()
        try:
            command = input()
        except EOFError:
            break
        builtin_commands = ["exit", "echo", "type", "pwd", "cd"]
        # print(command[:4])
        parts = parse_args(command)
        if command == "exit":
            break
        elif command[:4] == "echo":
            print(" ".join(parts[1:]))
        elif command[:4] == "type":
            if command[5:] in builtin_commands:
                print(command[5:] + " is a shell builtin")
            else:
                cmd = command[5:]
                path_dirs = os.environ.get("PATH", "").split(":")
                found = False
                for directory in path_dirs:
                    full_path = os.path.join(directory, cmd)
                    if os.path.isfile(full_path) and os.access(full_path, os.X_OK):
                        print(f"{cmd} is {full_path}")
                        found = True
                        break
                if not found:
                    print(f"{cmd}: not found")
        elif command == "pwd":
            print(os.getcwd())
        elif parts[0] == "cd":
            target = parts[1] if len(parts) > 1 else os.environ.get("HOME", "/")
            if target == "~":
                target = os.environ.get("HOME", "/")
            try:
                os.chdir(target)
            except FileNotFoundError:
                print(f"cd: {target}: No such file or directory")
        else:
            cmd = parts[0]
            args = parts[1:]
            path_dirs = os.environ.get("PATH", "").split(":")
            found = False
            for directory in path_dirs:
                full_path = os.path.join(directory, cmd)
                if os.path.isfile(full_path) and os.access(full_path, os.X_OK):
                    subprocess.run([cmd] + args, executable=full_path)
                    found = True
                    break
            if not found:
                print(f"{command}: command not found")


if __name__ == "__main__":
    main()