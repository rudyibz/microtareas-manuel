import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json, os, threading, time

DATA_FILE = "data.json"

# -------------------- Datos --------------------
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"tasks": [], "settings": {"timer_minutes":5,"sound":True,"dark_mode":False}}

def save_data():
    with open(DATA_FILE,"w") as f:
        json.dump(data,f,indent=4)

data = load_data()

# -------------------- App --------------------
root = tk.Tk()
root.title("MicroTareas Beta")
root.geometry("900x500")

# -------------------- Funciones comunes --------------------
def toggle_dark_mode():
    data["settings"]["dark_mode"] = not data["settings"]["dark_mode"]
    apply_theme()
    save_data()

def apply_theme():
    bg = "#333" if data["settings"]["dark_mode"] else "#fff"
    fg = "#fff" if data["settings"]["dark_mode"] else "#000"
    
    root.configure(bg=bg)
    
    def set_widget_theme(widget):
        # aplicar bg a todos
        try:
            widget.configure(bg=bg)
        except:
            pass
        # aplicar fg solo si existe
        try:
            widget.configure(fg=fg)
        except:
            pass
        # aplicar recursivamente a hijos
        for child in widget.winfo_children():
            set_widget_theme(child)
    
    set_widget_theme(root)

# -------------------- Panel lateral --------------------
menu_frame = tk.Frame(root, width=150)
menu_frame.pack(side="left", fill="y")

content_frame = tk.Frame(root)
content_frame.pack(side="right", fill="both", expand=True)

def clear_content():
    for w in content_frame.winfo_children():
        w.destroy()

# -------------------- Sección Tareas --------------------
def show_tasks():
    clear_content()
    tk.Label(content_frame,text="Tareas", font=("Arial",16)).pack(pady=5)
    
    for i, task in enumerate(data["tasks"]):
        btn = tk.Button(content_frame,text=task["title"],anchor="w",
                        command=lambda i=i: show_microsteps(i))
        btn.pack(fill="x", padx=5, pady=2)
    tk.Button(content_frame,text="Nueva tarea",command=add_task).pack(pady=5)

def add_task():
    title = simpledialog.askstring("Nueva tarea","Título de la tarea:")
    if not title: return
    note = simpledialog.askstring("Nota opcional","Nota:")
    data["tasks"].append({"title":title,"note":note or "","microsteps":[]})
    save_data()
    show_tasks()

def show_microsteps(task_index):
    clear_content()
    task = data["tasks"][task_index]
    tk.Label(content_frame,text=f"{task['title']} - {task['note']}", font=("Arial",14)).pack(pady=5)
    
    # Barra progreso
    total = len(task["microsteps"])
    done = sum(1 for s in task["microsteps"] if s["done"])
    tk.Label(content_frame,text=f"{done}/{total} completadas").pack()
    ttk.Progressbar(content_frame, length=300, maximum=total, value=done).pack(pady=5)
    
    for j, step in enumerate(task["microsteps"]):
        var = tk.BooleanVar(value=step["done"])
        cb = tk.Checkbutton(content_frame,text=step["text"],variable=var,
                            command=lambda j=j: toggle_microstep(task_index,j))
        cb.pack(anchor="w")
        tk.Button(content_frame,text="Eliminar",command=lambda j=j: delete_microstep(task_index,j)).pack(anchor="w")
    
    tk.Button(content_frame,text="Añadir micro-paso",command=lambda:add_microstep(task_index)).pack(pady=5)
    tk.Button(content_frame,text="Borrar tarea",command=lambda:delete_task(task_index)).pack(pady=5)
    tk.Button(content_frame,text="Volver",command=show_tasks).pack(pady=5)

def add_microstep(task_index):
    text = simpledialog.askstring("Nuevo micro-paso","Descripción:")
    if not text or text.strip()=="": messagebox.showwarning("Error","El micro-paso no puede estar vacío"); return
    data["tasks"][task_index]["microsteps"].append({"text":text,"done":False})
    save_data()
    show_microsteps(task_index)

def toggle_microstep(task_index, step_index):
    data["tasks"][task_index]["microsteps"][step_index]["done"] = not data["tasks"][task_index]["microsteps"][step_index]["done"]
    save_data()
    show_microsteps(task_index)

def delete_microstep(task_index, step_index):
    data["tasks"][task_index]["microsteps"].pop(step_index)
    save_data()
    show_microsteps(task_index)

def delete_task(task_index):
    if messagebox.askyesno("Confirmar","Borrar tarea?"):
        data["tasks"].pop(task_index)
        save_data()
        show_tasks()

# -------------------- Sección Hoy --------------------
timer_label = tk.Label(content_frame,text="",font=("Arial",14))
def show_today():
    clear_content()
    tk.Label(content_frame,text="Hoy",font=("Arial",16)).pack(pady=5)
    tk.Button(content_frame,text="Siguiente paso",command=next_step).pack(pady=5)
    tk.Button(content_frame,text="Empezar temporizador",command=start_timer).pack(pady=5)
    timer_label.pack(pady=5)

def next_step():
    for task in data["tasks"]:
        for step in task["microsteps"]:
            if not step["done"]:
                messagebox.showinfo("Siguiente paso", f"Tarea: {task['title']}\nPaso: {step['text']}")
                return
    messagebox.showinfo("Hoy","¡Todos los micro-pasos completados!")

def start_timer(minutes=None):
    if minutes is None: minutes = data["settings"]["timer_minutes"]
    def countdown(t):
        while t>0:
            mins, secs = divmod(t,60)
            timer_label.config(text=f"{mins:02d}:{secs:02d}")
            time.sleep(1)
            t-=1
        timer_label.config(text="¡Tiempo terminado!")
        if messagebox.askyesno("Tiempo terminado","¿Seguir 10 min más?"):
            countdown(10*60)
    threading.Thread(target=countdown,args=(minutes*60,),daemon=True).start()

# -------------------- Sección Ajustes --------------------
def show_settings():
    clear_content()
    tk.Label(content_frame,text="Ajustes",font=("Arial",16)).pack(pady=5)
    tk.Button(content_frame,text="Ajustar temporizador",command=set_timer).pack(pady=5)
    tk.Button(content_frame,text="Activar/Desactivar sonido",command=toggle_sound).pack(pady=5)
    tk.Button(content_frame,text="Modo oscuro",command=toggle_dark_mode).pack(pady=5)

def set_timer():
    val = simpledialog.askinteger("Ajustar temporizador","Minutos:",minvalue=1)
    if val: data["settings"]["timer_minutes"]=val; save_data()

def toggle_sound(): data["settings"]["sound"]=not data["settings"]["sound"]; save_data()

# -------------------- Menú lateral --------------------
tk.Button(menu_frame,text="Tareas",width=20,command=show_tasks).pack(pady=5)
tk.Button(menu_frame,text="Hoy",width=20,command=show_today).pack(pady=5)
tk.Button(menu_frame,text="Ajustes",width=20,command=show_settings).pack(pady=5)

# -------------------- Inicialización --------------------
apply_theme()
show_tasks()
root.mainloop()
