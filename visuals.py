import time
import datetime
from colors import colored, BOLD, RESET

AIRPLANE = r"""
                     __|__
              --@--@--(_)--@--@--
"""

BIG_AIRPLANE = r"""
            ______
            _\ _~-\___
    =  = ==(____AA____D
                \_____\___________________,-~~~~~~~`-.._
                /     o O o o o o O O o o o o o o O o  |\_
                `~-.__        ___..----..                  )
                      `---~~\___________/------------`````
                      =  ===(_________D
"""


def show_banner():
    """Print the big airplane picture, the title and today's date/time."""
    print(colored(BOLD+BIG_AIRPLANE, "title"))
    print(colored(BOLD + "      AIRPORT GATE ALLOCATION & DELAY MANAGER", "title"))
    print(colored("      Group 30", "title"))
    now = datetime.datetime.now()
    print(f"      Today: {now.strftime('%d %B %Y')}   Time: {now.strftime('%I:%M %p')}")
    print()


def takeoff_animation():
    """A small plane moves along the runway and takes off."""
    plane = "--@--(_)--@-->"
    print(colored("Taking off...", "Delayed"))
    for step in range(0, 46, 3):
        # "\r" goes back to the start of the same line, so the plane
        # is drawn again a little further to the right
        print("\r" + " " * step + plane, end="", flush=True)
        time.sleep(0.08)
    print()
    print("_" * 62 + "  " + colored("Airborne!", "On Time"))
    print()


def landing_animation():
    """The plane comes in from the right and lands (used when exiting)."""
    plane = "<--@--(_)--@--"
    print(colored("Landing...", "Delayed"))
    for step in range(45, -1, -3):
        print("\r" + " " * step + plane + " " * 4, end="", flush=True)
        time.sleep(0.08)
    print()
    print("_" * 62 + "  " + colored("Landed safely!", "On Time"))


def section_title(text):
    """Print a heading with a small plane, used above every menu result."""
    print()
    print(colored("  __|__", "title"))
    print(colored("--o-(_)-o--  " + BOLD + text + RESET, "title"))
    print(colored("-" * 50, "title"))
