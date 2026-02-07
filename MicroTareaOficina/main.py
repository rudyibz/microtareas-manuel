
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import json
import os
import threading
import time

DATA_FILE = "data.json"

# -------------------- Manejo de datos --------------------
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"tasks": [], "settings": {"timer_minutes": 5, "sound": True}}

def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

data = load_data()

# -------------------- App --------------------
root = tk.Tk()
root.title("MicroTareas App")
root.geometry("800x500")

# -------------------- Funciones Tareas --------------------
def add_task():
    title = simpledialog.askstring("Nueva tarea", "Título de la tarea:")
    if not title:
        return
    note = simpledialog.askstring("Nota opcional", "Nota:")
    data["tasks"].append({"title": title, "note": note or "", "microsteps": []})
    refresh_tasks()
    save_data()

def delete_task(index):
    if messagebox.askyesno("Confirmar", "¿Borrar esta tarea?"):
        data["tasks"].pop(index)
        refresh_tasks()
        save_data()

def add_microstep(task_index):
    text = simpledialog.askstring("Nuevo micro-paso", "Descripción:")
    if not text or text.strip() == "":
        messagebox.showwarning("Error", "El micro-paso no puede estar vacío")
        return
    data["tasks"][task_index]["microsteps"].append({"text": text, "done": False})
    refresh_tasks()
    save_data()

def toggle_microstep(task_index, step_index):
    step = data["tasks"][task_index]["microsteps"][step_index]
    step["done"] = not step["done"]
    refresh_tasks()
    save_data()

def delete_microstep(task_index, step_index):
    data["tasks"][task_index]["microsteps"].pop(step_index)
    refresh_tasks()
    save_data()

# -------------------- Sección Tareas --------------------
task_frame = tk.Frame(root, width=200)
task_frame.pack(side="left", fill="y")

microstep_frame = tk.Frame(root)
microstep_frame.pack(side="right", fill="both", expand=True)

def refresh_tasks():
    for widget in task_frame.winfo_children():
        widget.destroy()
    for i, task in enumerate(data["tasks"]):
        btn = tk.Button(task_frame, text=task["title"], anchor="w",
                        command=lambda i=i: show_microsteps(i))
        btn.pack(fill="x")
    tk.Button(task_frame, text="Nueva tarea", command=add_task).pack(pady=5)

def show_microsteps(task_index):
    for widget in microstep_frame.winfo_children():
        widget.destroy()
    task = data["tasks"][task_index]
    tk.Label(microstep_frame, text=f"{task['title']} - {task['note']}", font=("Arial", 14)).pack(pady=5)
    
    # Barra de progreso
    total = len(task["microsteps"])
    done = sum(1 for step in task["microsteps"] if step["done"])
    progress_text = f"{done}/{total} completadas"
    tk.Label(microstep_frame, text=progress_text).pack()
    
    progress_bar = ttk.Progressbar(microstep_frame, length=300, maximum=total, value=done)
    progress_bar.pack(pady=5)
    
    for j, step in enumerate(task["microsteps"]):
        var = tk.BooleanVar(value=step["done"])
        cb = tk.Checkbutton(microstep_frame, text=step["text"], variable=var,
                            command=lambda j=j: toggle_microstep(task_index, j))
        cb.pack(anchor="w")
        tk.Button(microstep_frame, text="Eliminar", command=lambda j=j: delete_microstep(task_index, j)).pack(anchor="w")

    tk.Button(microstep_frame, text="Añadir micro-paso", command=lambda: add_microstep(task_index)).pack(pady=5)
    tk.Button(microstep_frame, text="Borrar tarea", command=lambda: delete_task(task_index)).pack(pady=5)

refresh_tasks()

# -------------------- Sección Hoy --------------------
def next_step():
    for task in data["tasks"]:
        for step in task["microsteps"]:
            if not step["done"]:
                messagebox.showinfo("Siguiente paso", f"Tarea: {task['title']}\nPaso: {step['text']}")
                return
    messagebox.showinfo("Hoy", "¡Todos los micro-pasos completados!")

def start_timer(minutes=None):
    if minutes is None:
        minutes = data["settings"]["timer_minutes"]
    def countdown(t):
        while t > 0:
            mins, secs = divmod(t, 60)
            root.title(f"MicroTareas App - Temporizador {mins:02d}:{secs:02d}")
            time.sleep(1)
            t -= 1
        root.title("MicroTareas App")
        if messagebox.askyesno("Tiempo terminado", "¿Seguir 10 min más?"):
            countdown(10*60)
    threading.Thread(target=countdown, args=(minutes*60,), daemon=True).start()

# -------------------- Sección Ajustes --------------------
def set_timer():
    val = simpledialog.askinteger("Ajustar temporizador", "Minutos:", minvalue=1)
    if val:
        data["settings"]["timer_minutes"] = val
        save_data()

def toggle_sound():
    data["settings"]["sound"] = not data["settings"]["sound"]
    save_data()

settings_frame = tk.Frame(root)
settings_frame.pack(side="bottom", fill="x", pady=5)
tk.Button(settings_frame, text="Siguiente paso", command=next_step).pack(side="left", padx=5)
tk.Button(settings_frame, text="Empezar temporizador", command=start_timer).pack(side="left", padx=5)
tk.Button(settings_frame, text="Ajustar temporizador", command=set_timer).pack(side="left", padx=5)
tk.Button(settings_frame, text="Activar/Desactivar sonido", command=toggle_sound).pack(side="left", padx=5)

root.mainloop()
