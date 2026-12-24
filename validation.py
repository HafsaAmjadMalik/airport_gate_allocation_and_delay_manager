
def get_int(prompt, low, high):
    """Ask for a whole number between low and high (both included)."""
    while True:
        text = input(prompt)
        try:
            value = int(text)                        # R2: convert input with int()
        except ValueError:
            print("  Please type a whole number (no letters).")
            continue
        if value < low or value > high:              # R3: logical or
            print(f"  Number must be from {low} to {high}.")
            continue
        return value


def get_float(prompt, low, high):
    """Ask for a decimal number between low and high, e.g. 1.5"""
    while True:
        text = input(prompt)
        try:
            value = float(text)                      # R2: convert input with float()
        except ValueError:
            print("  Please type a number, e.g. 1.5")
            continue
        if value < low or value > high:
            print(f"  Number must be from {low} to {high}.")
            continue
        return value


def get_text(prompt):
    """Ask for text that is not empty. Extra spaces are removed."""
    while True:
        text = input(prompt).strip()
        if text == "":
            print("  This cannot be empty.")
        else:
            return text


def get_choice(prompt, options):
    """Ask until the user types one of the allowed options (e.g. S, M, L)."""
    while True:
        text = input(prompt).strip().upper()
        if text in options:                          # R3: membership (in)
            return text
        print("  Please type one of:", ", ".join(options))
