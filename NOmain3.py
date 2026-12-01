import builtins
import os
import queue
import threading
import tkinter as tk

root = tk.Tk()
root.title("Rift of Worlds: Soul Bound")
root.geometry("850x580")
root.configure(bg="#111111")

text_area = tk.Text(
    root,
    bg="#111111",
    fg="#E6E6E6",
    font=("Segoe UI Emoji", 12),
    wrap="word",
    state="disabled",
    padx=16,
    pady=16,
    borderwidth=0,
)
text_area.pack(expand=True, fill="both")

entry_var = tk.StringVar()
entry = tk.Entry(
    root,
    textvariable=entry_var,
    bg="#1E1E1E",
    fg="#FFFFFF",
    insertbackground="#FFFFFF",
    font=("Segoe UI Emoji", 12),
    borderwidth=6,
    relief="flat",
)
entry.pack(fill="x", padx=16, pady=(0, 16))
entry.focus_set()

input_queue = queue.Queue()
waiting_for_input = threading.Event()


def _append_text(text):
  text_area.config(state="normal")
  text_area.insert("end", text)
  text_area.see("end")
  text_area.config(state="disabled")


def gui_print(*args, sep=" ", end="\n", **kwargs):
  msg = sep.join(str(a) for a in args) + end
  root.after(0, _append_text, msg)


def gui_input(prompt=""):
  if prompt:
    gui_print(prompt, end="")
  waiting_for_input.set()
  user_input = input_queue.get()
  waiting_for_input.clear()
  gui_print(f"{user_input}\n")
  return user_input


def on_enter(event=None):
  if waiting_for_input.is_set():
    value = entry_var.get()
    entry_var.set("")
    input_queue.put(value)
  return "break"


entry.bind("<Return>", on_enter)

builtins.print = gui_print
builtins.input = gui_input


def run_game():
  try:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(base_dir, "Rift_of_Worlds_Soul_Bound"),
        os.path.join(base_dir, "Rift_of_Worlds_Soul_Bound.py"),
    ]
    game_path = next((p for p in candidates if os.path.exists(p)), None)
    if not game_path:
      raise FileNotFoundError(
          "Не найден файл игры рядом с Rift_of_Worlds_GUI.py"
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
