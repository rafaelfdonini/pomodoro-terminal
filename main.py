import time
import json
import winsound
import msvcrt
from datetime import date, datetime
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.live import Live
from rich.align import Align
from rich import box

FOCUS_MIN = 25
SHORT_BREAK_MIN = 5
LONG_BREAK_MIN = 15
LONG_BREAK_EVERY = 4

LOG_FILE = Path(__file__).parent / "log.json"
console = Console()


def load_log():
    if LOG_FILE.exists():
        return json.loads(LOG_FILE.read_text(encoding="utf-8"))
    return {"sessions": []}


def save_log(log):
    LOG_FILE.write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")


def today_pomodoros(log):
    today = date.today().isoformat()
    return sum(1 for s in log["sessions"] if s["date"] == today and s["type"] == "focus")


def log_focus(log):
    log["sessions"].append({
        "date": date.today().isoformat(),
        "time": datetime.now().strftime("%H:%M"),
        "type": "focus",
    })
    save_log(log)


def beep_done():
    try:
        for freq, dur in [(600, 200), (800, 200), (1000, 400)]:
            winsound.Beep(freq, dur)
            time.sleep(0.05)
    except Exception:
        pass


def fmt(seconds):
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


SESSION_META = {
    "focus":       ("FOCO",        "red",   "🍅"),
    "short_break": ("PAUSA CURTA", "green", "☕"),
    "long_break":  ("PAUSA LONGA", "cyan",  "🌿"),
}


def make_panel(kind, remaining, total, paused, done_today, pomodoro_num):
    label, color, icon = SESSION_META[kind]
    pct = 1.0 - remaining / total
    bar_w = 28
    filled = int(bar_w * pct)
    bar = "█" * filled + "░" * (bar_w - filled)

    t = Text(justify="center")
    t.append(f"\n{icon}  {label}\n\n", style=f"bold {color}")
    t.append(f"  {fmt(remaining)}  ", style=f"bold {color}", no_wrap=True)
    t.append(f"\n\n  [{bar}]  {int(pct * 100)}%\n\n", style=color)

    if paused:
        t.append("  ⏸  PAUSADO\n\n", style="bold yellow")
    else:
        t.append("\n\n")

    tomatoes = "🍅" * done_today if done_today else "—"
    t.append(f"  Hoje: {tomatoes}\n\n", style="dim")
    t.append("  [Espaço] Pausar   [S] Pular   [Q] Sair", style="dim italic")

    return Align(
        Panel(
            Align(t, align="center"),
            title=f"[bold]Pomodoro #{pomodoro_num}[/bold]",
            box=box.DOUBLE,
            border_style=color,
            width=52,
        ),
        align="center",
    )


def run_session(kind, minutes, log, pomodoro_num):
    total = minutes * 60
    remaining_f = float(total)
    paused = False
    done_today = today_pomodoros(log)
    last = time.monotonic()

    with Live(refresh_per_second=4, console=console, screen=False) as live:
        while remaining_f > 0:
            now = time.monotonic()
            dt = now - last
            last = now

            while msvcrt.kbhit():
                ch = msvcrt.getch().lower()
                if ch == b" ":
                    paused = not paused
                elif ch == b"s":
                    return "skip"
                elif ch == b"q":
                    return "quit"

            if not paused:
                remaining_f -= dt

            remaining = max(0, int(remaining_f))
            live.update(make_panel(kind, remaining, total, paused, done_today, pomodoro_num))
            time.sleep(0.15)

    if kind == "focus":
        log_focus(log)

    beep_done()
    return "done"


def main():
    console.clear()
    intro = Text(justify="center")
    intro.append("\n🍅  Pomodoro Terminal\n\n", style="bold red")
    intro.append("Mantenha o foco com a Técnica Pomodoro.\n\n", style="dim")
    intro.append(f"  Foco:        {FOCUS_MIN} min\n", style="white")
    intro.append(f"  Pausa curta: {SHORT_BREAK_MIN} min\n", style="white")
    intro.append(f"  Pausa longa: {LONG_BREAK_MIN} min  (a cada {LONG_BREAK_EVERY} 🍅)\n\n", style="white")
    intro.append("Pressione Enter para começar...", style="dim italic")

    console.print(
        Align(
            Panel(Align(intro, align="center"), box=box.DOUBLE, border_style="red", width=52),
            align="center",
        )
    )
    input()

    log = load_log()

    while True:
        # Focus session
        num = today_pomodoros(log) + 1
        result = run_session("focus", FOCUS_MIN, log, num)
        if result == "quit":
            break
        if result == "done":
            console.print("\n[bold green]  ✓ Pomodoro concluído! Hora de descansar.[/bold green]")
        else:
            console.print("\n[dim]  Sessão pulada.[/dim]")

        console.print("[dim]  Pressione Enter para iniciar a pausa...[/dim]")
        input()

        # Break session
        total_today = today_pomodoros(log)
        if total_today > 0 and total_today % LONG_BREAK_EVERY == 0:
            kind, mins = "long_break", LONG_BREAK_MIN
        else:
            kind, mins = "short_break", SHORT_BREAK_MIN

        result = run_session(kind, mins, log, total_today)
        if result == "quit":
            break

        console.print("\n[bold cyan]  ✓ Pausa encerrada! Vamos focar.[/bold cyan]")
        console.print("[dim]  Pressione Enter para o próximo pomodoro...[/dim]")
        input()

    # Summary
    log = load_log()
    total = today_pomodoros(log)
    console.print(f"\n[bold]Resumo do dia:[/bold] {total} 🍅 pomodoro(s) concluído(s). Até logo!\n")


if __name__ == "__main__":
    main()
