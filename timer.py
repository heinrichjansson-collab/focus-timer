#!/usr/bin/env python3
import time
import sys
import os
import signal
from datetime import datetime

# ANSI colors
RED     = "\033[91m"
GREEN   = "\033[92m"
YELLOW  = "\033[93m"
CYAN    = "\033[96m"
BOLD    = "\033[1m"
DIM     = "\033[2m"
RESET   = "\033[0m"

WORK_MIN    = 25
SHORT_MIN   = 5
LONG_MIN    = 15
LONG_EVERY  = 4

sessions_done = 0
stats = []


def clear():
    os.system("clear")


def beep(times=1):
    for _ in range(times):
        sys.stdout.write("\a")
        sys.stdout.flush()
        time.sleep(0.2)


def bar(elapsed, total, width=40):
    filled = int(width * elapsed / total)
    pct = int(100 * elapsed / total)
    b = "█" * filled + "░" * (width - filled)
    return f"[{b}] {pct}%"


def fmt_time(seconds):
    m, s = divmod(seconds, 60)
    return f"{m:02d}:{s:02d}"


def run_phase(label, color, minutes):
    total = minutes * 60
    start = time.time()
    try:
        while True:
            elapsed = time.time() - start
            remaining = total - elapsed
            if remaining <= 0:
                break
            clear()
            print(f"\n  {BOLD}{color}{label}{RESET}\n")
            print(f"  {color}{bar(elapsed, total)}{RESET}")
            print(f"\n  Zeit verbleibend: {BOLD}{fmt_time(int(remaining))}{RESET}")
            print(f"\n  {DIM}Strg+C zum Abbrechen{RESET}")
            time.sleep(1)
    except KeyboardInterrupt:
        return False
    beep(2 if "Pause" in label else 1)
    return True


def show_stats():
    clear()
    print(f"\n  {BOLD}{CYAN}── Session-Statistik ──{RESET}\n")
    for i, (label, duration, t) in enumerate(stats, 1):
        print(f"  {i:>2}. {label:<20} {DIM}{duration} min  ({t}){RESET}")
    total_focus = sum(d for l, d, _ in stats if "Fokus" in l)
    print(f"\n  {BOLD}Fokuszeit gesamt: {GREEN}{total_focus} Minuten{RESET}")
    print()


def main():
    global sessions_done

    def handle_exit(sig, frame):
        show_stats()
        sys.exit(0)

    signal.signal(signal.SIGINT, handle_exit)

    clear()
    print(f"\n  {BOLD}{CYAN}🍅 Focus Timer{RESET}")
    print(f"  {DIM}{WORK_MIN} min Fokus · {SHORT_MIN} min Pause · alle {LONG_EVERY} Sessions {LONG_MIN} min lange Pause{RESET}\n")
    input(f"  Enter zum Starten...")

    while True:
        sessions_done += 1
        label = f"Fokus #{sessions_done}"
        t = datetime.now().strftime("%H:%M")
        ok = run_phase(label, GREEN, WORK_MIN)
        if not ok:
            break
        stats.append((label, WORK_MIN, t))

        if sessions_done % LONG_EVERY == 0:
            pause_label = f"Lange Pause #{sessions_done // LONG_EVERY}"
            t = datetime.now().strftime("%H:%M")
            ok = run_phase(pause_label, YELLOW, LONG_MIN)
            if not ok:
                break
            stats.append((pause_label, LONG_MIN, t))
        else:
            pause_label = f"Kurze Pause"
            t = datetime.now().strftime("%H:%M")
            ok = run_phase(pause_label, CYAN, SHORT_MIN)
            if not ok:
                break
            stats.append((pause_label, SHORT_MIN, t))

    show_stats()


if __name__ == "__main__":
    main()
