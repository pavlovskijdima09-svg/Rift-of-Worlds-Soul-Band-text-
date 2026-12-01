import builtins
import os
import queue
import re
import sys
import threading
import tkinter as tk

root = tk.Tk()
root.title("Rift of Worlds: Soul Bound")
root.geometry("900x630")
root.minsize(640, 420)
root.configure(bg="#0E0F12")

# --- ОСНОВНОЙ КОНТЕЙНЕР ТЕКСТА + СКРОЛЛБАР ---
text_frame = tk.Frame(root, bg="#0E0F12")
text_frame.pack(expand=True, fill="both", padx=14, pady=(14, 8))

scrollbar = tk.Scrollbar(
    text_frame,
    bg="#1D2026",
    troughcolor="#121418",
    activebackground="#343A46",
    highlightthickness=0,
    bd=0,
)
scrollbar.pack(side="right", fill="y")

text_area = tk.Text(
    text_frame,
    bg="#121418",
    fg="#E6E8EE",
    font=("Segoe UI Emoji", 12),
    wrap="word",
    state="disabled",
    padx=16,
    pady=14,
    spacing1=2,
    spacing3=4,
    borderwidth=0,
    highlightthickness=1,
    highlightbackground="#222630",
    yscrollcommand=scrollbar.set,
)
text_area.pack(side="left", expand=True, fill="both")
scrollbar.config(command=text_area.yview)


def on_mouse_wheel(event):
  if event.delta:
    steps = int(-1 * (event.delta / 120))
    if steps == 0:
      steps = -1 if event.delta > 0 else 1
    text_area.yview_scroll(steps, "units")
    return "break"


text_area.bind("<MouseWheel>", on_mouse_wheel)
scrollbar.bind("<MouseWheel>", on_mouse_wheel)

# --- ТЕГИ ПОДСВЕТКИ КЛЮЧЕВЫХ СЛОВ ---
text_area.tag_configure("crit_danger", foreground="#FF5C6C")
text_area.tag_configure("gold_win", foreground="#F5C451")
text_area.tag_configure("heal_good", foreground="#6EE79C")
text_area.tag_configure("hp_stat", foreground="#67D4FF")
text_area.tag_configure("magic_accent", foreground="#C099FF")
text_area.tag_configure("player_cmd", foreground="#9AA5B4")

HIGHLIGHT_RULES = [
    (
        re.compile(
            r"(КРИТИЧЕСКИЙ УДАР!?|ВЫ ПОГИБЛИ\.\.\.|ЛОВУШКА СРАБОТАЛА!|"
            r"ОСТОРОЖНО! ЭТО ЛОВУШКА!!!|ОСТОРОЖНО! ЛОВУШКА!!!|ПРОМАХ!)",
            re.IGNORECASE,
        ),
        "crit_danger",
    ),
    (
        re.compile(
            r"(ВЫ ПОБЕДИЛИ!?|ПОБЕДА!?|ВЫ ПОБЕДИЛИ ОРКА!?|ЗОЛОТ\w*|ЗОЛОТО|"
            r"АМУЛЕТ ОРКА|ПОЛУЧЕН АМУЛЕТ ОРКА)",
            re.IGNORECASE,
        ),
        "gold_win",
    ),
    (
        re.compile(
            r"(ВЫ ВЫПИЛИ ЗЕЛЬЕ ЛЕЧЕНИЯ!|КУПЛЕН\w*\s+ЗЕЛЬЕ|КУПЛЕН\w*\s+ЗАТОЧЕННЫЙ"
            r"\s+МЕЧ|ВАШ КЛАН:)",
            re.IGNORECASE,
        ),
        "heal_good",
    ),
    (
        re.compile(r"(\bHP\b|\bМАКС\.?\s*HP\b|\bУРОНА\b)", re.IGNORECASE),
        "hp_stat",
    ),
    (
        re.compile(
            r"(МАГИЧЕСКАЯ СИЛА|ЗАКЛИНАНИЕ ПЕРЕВОДА|СУНДУК!|МАГАЗИН)",
            re.IGNORECASE,
        ),
        "magic_accent",
    ),
]

# --- ПОЛЕ ВВОДА ---
entry_var = tk.StringVar()
entry = tk.Entry(
    root,
    textvariable=entry_var,
    bg="#1A1D24",
    fg="#FFFFFF",
    insertbackground="#F5C451",
    font=("Segoe UI Emoji", 12),
    borderwidth=0,
    highlightthickness=1,
    highlightbackground="#2B303C",
    highlightcolor="#F5C451",
)
entry.pack(fill="x", padx=14, pady=(0, 8), ipady=7)
entry.focus_set()
entry.bind("<MouseWheel>", on_mouse_wheel)

# --- ПАНЕЛЬ БЫСТРЫХ КНОПОК ---
buttons_bar = tk.Frame(root, bg="#0E0F12")
buttons_bar.pack(fill="x", padx=14, pady=(0, 14))

input_queue = queue.Queue()
waiting_for_input = threading.Event()


def submit_command(text_value):
  if waiting_for_input.is_set():
    entry_var.set("")
    input_queue.put(text_value)
    entry.focus_set()


def on_enter(event=None):
  if waiting_for_input.is_set():
    value = entry_var.get()
    submit_command(value)
  return "break"


entry.bind("<Return>", on_enter)


def make_quick_btn(parent, label, command_text, accent_fg="#E6E8EE"):
  btn = tk.Button(
      parent,
      text=label,
      bg="#1A1D24",
      fg=accent_fg,
      activebackground="#272C36",
      activeforeground="#FFFFFF",
      font=("Segoe UI Emoji", 10),
      relief="flat",
      bd=0,
      padx=12,
      pady=6,
      cursor="hand2",
      highlightthickness=1,
      highlightbackground="#2A2F3B",
      command=lambda val=command_text: submit_command(val),
  )
  btn.pack(side="left", padx=(0, 8))
  return btn


make_quick_btn(buttons_bar, "⚔️ Атака (Enter)", "", "#FF8A93")
make_quick_btn(buttons_bar, "🎒 Инвентарь", "инвентарь", "#F5C451")
make_quick_btn(buttons_bar, "✅ Да", "да", "#6EE79C")
make_quick_btn(buttons_bar, "❌ Нет", "нет", "#9AA5B4")


def _apply_highlights(start_index, end_index):
  chunk = text_area.get(start_index, end_index)
  for pattern, tag_name in HIGHLIGHT_RULES:
    for match in pattern.finditer(chunk):
      m_start = f"{start_index}+{match.start()}c"
      m_end = f"{start_index}+{match.end()}c"
      text_area.tag_add(tag_name, m_start, m_end)


def _append_text(text, tag=None):
  text_area.config(state="normal")
  start_idx = text_area.index("end-1c")
  text_area.insert("end", text)
  end_idx = text_area.index("end-1c")
  _apply_highlights(start_idx, end_idx)
  if tag:
    text_area.tag_add(tag, start_idx, end_idx)
  text_area.see("end")
  text_area.config(state="disabled")


def gui_print(*args, sep=" ", end="\n", **kwargs):
  msg = sep.join(str(a) for a in args) + end
  root.after(0, _append_text, msg, None)


def gui_input(prompt=""):
  if prompt:
    root.after(0, _append_text, prompt, None)
  waiting_for_input.set()
  user_input = input_queue.get()
  waiting_for_input.clear()
  root.after(0, _append_text, f"{user_input}\n", "player_cmd")
  return user_input


builtins.print = gui_print
builtins.input = gui_input


def _get_search_dirs():
  dirs = []
  if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
    dirs.append(sys._MEIPASS)
    dirs.append(os.path.dirname(os.path.abspath(sys.executable)))
  else:
    dirs.append(os.path.dirname(os.path.abspath(__file__)))
  return dirs


def run_game():
  try:
    game_path = None
    for base_dir in _get_search_dirs():
      for name in ("Rift_of_Worlds_Soul_Bound", "Rift_of_Worlds_Soul_Bound.py"):
        candidate = os.path.join(base_dir, name)
        if os.path.exists(candidate):
          game_path = candidate
          break
      if game_path:
        break

    if not game_path:
      raise FileNotFoundError(
          "Не найден встроенный файл игры Rift_of_Worlds_Soul_Bound"
      )

    with open(game_path, "r", encoding="utf-8") as f:
      source_code = f.read()

    game_globals = {"__name__": "__main__", "__file__": game_path}
    exec(compile(source_code, game_path, "exec"), game_globals)
  except SystemExit:
    pass
  except Exception as err:
    gui_print(f"\n[ОШИБКА]: {err}\n")


threading.Thread(target=run_game, daemon=True).start()

root.mainloop()
