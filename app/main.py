import sys
import os
import subprocess


def parse_args(command):
    args = []
    current = ""
    in_single_quote = False
    in_double_quote = False
    escaped = False

    for char in command:
        if escaped:
            if in_double_quote and char not in ('"', '\\'):
                current += '\\'
            current += char
            escaped = False
        elif char == "\\" and not in_single_quote:
            escaped = True
        elif char == "'" and not in_single_quote and not in_double_quote:
            in_single_quote = True
        elif char == "'" and in_single_quote:
            in_single_quote = False
        elif char == '"' and not in_double_quote and not in_single_quote:
            in_double_quote = True
        elif char == '"' and in_double_quote:
            in_double_quote = False
        elif char == " " and not in_single_quote and not in_double_quote:
            if current:
                args.append(current)
                current = ""
        else:
            current += char

    if current:
        args.append(current)

    return args


def get_redirect(parts):
    stdout_file = None
    stdout_mode = "w"
    stderr_file = None
    stderr_mode = "w"
    filtered = []
    i = 0
    while i < len(parts):
        if parts[i] in (">>", "1>>"):
            if i + 1 < len(parts):
                stdout_file = parts[i + 1]
                stdout_mode = "a"
                i += 2
            else:
                i += 1
        elif parts[i] in (">", "1>"):
            if i + 1 < len(parts):
                stdout_file = parts[i + 1]
                stdout_mode = "w"
                i += 2
            else:
                i += 1
        elif parts[i] == "2>>":
            if i + 1 < len(parts):
                stderr_file = parts[i + 1]
                stderr_mode = "a"
                i += 2
            else:
                i += 1
        elif parts[i] == "2>":
            if i + 1 < len(parts):
                stderr_file = parts[i + 1]
                stderr_mode = "w"
                i += 2
            else:
                i += 1
        else:
            filtered.append(parts[i])
            i += 1
    return filtered, stdout_file, stdout_mode, stderr_file, stderr_mode


def reap_jobs(jobs):
    """Check for finished jobs, print Done lines, return updated jobs list."""
    finished = [job for job in jobs if job[2].poll() is not None]
    still_running = [job for job in jobs if job[2].poll() is None]
    all_jobs = sorted(finished + still_running, key=lambda j: j[0])
    for i, job in enumerate(all_jobs):
        if i == len(all_jobs) - 1:
            marker = "+"
        elif i == len(all_jobs) - 2:
            marker = "-"
        else:
            marker = " "
        if job in finished:
            status = f"{'Done':<23}"
            print(f"[{job[0]}]{marker}  {status} {job[1]}")
    return still_running


def main():
    jobs = []
    job_counter = 0

    while True:
        jobs = reap_jobs(jobs)
        sys.stdout.write("$ ")
        sys.stdout.flush()
        try:
            command = input()
        except EOFError:
            break

        builtin_commands = ["exit", "echo", "type", "pwd", "cd", "jobs"]
        parts = parse_args(command)

        if not parts:
            continue

        background = parts[-1] == "&"
        if background:
            parts = parts[:-1]

        if not parts:
            continue

        parts, stdout_file, stdout_mode, stderr_file, stderr_mode = get_redirect(parts)
        stdout = open(stdout_file, stdout_mode) if stdout_file else None
        stderr = open(stderr_file, stderr_mode) if stderr_file else None

        try:
            if parts[0] == "exit":
                break
            elif parts[0] == "jobs":
                finished = [job for job in jobs if job[2].poll() is not None]
                still_running = [job for job in jobs if job[2].poll() is None]
                all_jobs = sorted(finished + still_running, key=lambda j: j[0])
                for i, job in enumerate(all_jobs):
                    if i == len(all_jobs) - 1:
                        marker = "+"
                    elif i == len(all_jobs) - 2:
                        marker = "-"
                    else:
                        marker = " "
                    if job in finished:
                        status = f"{'Done':<23}"
                        print(f"[{job[0]}]{marker}  {status} {job[1]}", file=stdout or sys.stdout)
                    else:
                        status = f"{'Running':<23}"
                        print(f"[{job[0]}]{marker}  {status} {job[1]} &", file=stdout or sys.stdout)
                jobs = still_running
            elif parts[0] == "echo":
                print(" ".join(parts[1:]), file=stdout or sys.stdout)
            elif parts[0] == "type":
                cmd = parts[1] if len(parts) > 1 else ""
                if cmd in builtin_commands:
                    print(f"{cmd} is a shell builtin", file=stdout or sys.stdout)
                else:
                    path_dirs = os.environ.get("PATH", "").split(":")
                    found = False
                    for directory in path_dirs:
                        full_path = os.path.join(directory, cmd)
                        if os.path.isfile(full_path) and os.access(full_path, os.X_OK):
                            print(f"{cmd} is {full_path}", file=stdout or sys.stdout)
                            found = True
                            break
                    if not found:
                        print(f"{cmd}: not found", file=stdout or sys.stdout)
            elif parts[0] == "pwd":
                print(os.getcwd(), file=stdout or sys.stdout)
            elif parts[0] == "cd":
                target = parts[1] if len(parts) > 1 else os.environ.get("HOME", "/")
                if target == "~":
                    target = os.environ.get("HOME", "/")
                try:
                    os.chdir(target)
                except FileNotFoundError:
                    print(f"cd: {target}: No such file or directory", file=stderr or sys.stderr)
            else:
                cmd = parts[0]
                args = parts[1:]
                path_dirs = os.environ.get("PATH", "").split(":")
                found = False
                for directory in path_dirs:
                    full_path = os.path.join(directory, cmd)
                    if os.path.isfile(full_path) and os.access(full_path, os.X_OK):
                        if background:
                            proc = subprocess.Popen([cmd] + args, executable=full_path, stdout=stdout, stderr=stderr)
                            job_counter = (max(j[0] for j in jobs) + 1) if jobs else 1
                            full_cmd = " ".join([cmd] + args)
                            jobs.append([job_counter, full_cmd, proc])
                            print(f"[{job_counter}] {proc.pid}")
                        else:
                            subprocess.run([cmd] + args, executable=full_path, stdout=stdout, stderr=stderr)
                        found = True
                        break
                if not found:
                    print(f"{cmd}: command not found", file=stderr or sys.stderr)
        finally:
            if stdout:
                stdout.close()
            if stderr:
                stderr.close()


if __name__ == "__main__":
    main()