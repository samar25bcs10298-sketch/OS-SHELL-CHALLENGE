def parse_args(command):
    args = []
    current = ""
    in_single_quote = False
    in_double_quote = False

    for char in command:
        if char == "'" and not in_single_quote and not in_double_quote:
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