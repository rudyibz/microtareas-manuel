import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import json, os, threading, time, csv

DATA_FILE = "data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE,"r") as f: return json.load(f)
    return {"tasks":[],"settings":{"timer_minutes":5,"sound":True,"dark_mode":False,"internet_on":True}}

def save_data():
    with open(DATA_FILE,"w") as f: json.dump(data,f,indent=4)

data = load_data()
root = tk.Tk()
root.title("MicroTareas Gamma")
root.geometry("900x500")

# ----------- Aplicar tema y colores -----------
def apply_theme():
    bg = "#222" if data["settings"]["dark_mode"] else "#eee"
    fg = "#fff" if data["settings"]["dark_mode"] else "#000"
    root.configure(bg=bg)
    def set_widget(w):
        try: w.configure(bg=bg)
        except: pass
        try: w.configure(fg=fg)
        except: pass
        for c in w.winfo_children(): set_widget(c)
    set_widget(root)

def toggle_dark_mode(): data["settings"]["dark_mode"] = not data["settings"]["dark_mode"]; apply_theme(); save_data()
def toggle_internet(): data["settings"]["internet_on"] = not data["settings"]["internet_on"]; update_internet_label(); save_data()
def update_internet_label(): internet_btn.config(text="Internet: ON" if data["settings"]["internet_on"] else "Internet: OFF")

# ----------- Panel lateral -----------
menu_frame = tk.Frame(root,width=150)
menu_frame.pack(side="left",fill="y")
content_frame = tk.Frame(root)
content_frame.pack(side="right",fill="both",expand=True)
def clear_content(): [w.destroy() for w in content_frame.winfo_children()]

# ----------- Funciones Tareas -----------
def show_tasks(filter_text=""):
    clear_content()
    tk.Label(content_frame,text="Tareas",font=("Arial",16)).pack(pady=5)
    for i,task in enumerate(data["tasks"]):
        if filter_text.lower() not in task["title"].lower(): continue
        btn = tk.Button(content_frame,text=f"{task['title']} [{task.get('priority','Media')}]",anchor="w",
                        command=lambda i=i: show_microsteps(i))
        btn.pack(fill="x", padx=5, pady=2)
    tk.Button(content_frame,text="Nueva tarea",command=add_task).pack(pady=5)
    search = tk.Entry(content_frame)
    search.pack(pady=5)
    search.insert(0,"Buscar...")
    search.bind("<KeyRelease>", lambda e: show_tasks(search.get()))
    tk.Button(content_frame,text="Exportar CSV",command=export_csv).pack(pady=5)

def add_task():
    title = simpledialog.askstring("Nueva tarea","Título:")
    if not title: return
    note = simpledialog.askstring("Nota opcional","Nota:")
    priority = simpledialog.askstring("Prioridad","Alta/Media/Baja") or "Media"
    data["tasks"].append({"title":title,"note":note or "","microsteps":[],"priority":priority})
    save_data()
    show_tasks()

def show_microsteps(task_index):
    clear_content()
    task = data["tasks"][task_index]
    tk.Label(content_frame,text=f"{task['title']} - {task['note']} [{task.get('priority','Media')}]",font=("Arial",14)).pack(pady=5)
    total = len(task["microsteps"]); done = sum(1 for s in task["microsteps"] if s["done"])
    tk.Label(content_frame,text=f"{done}/{total} completadas").pack()
    ttk.Progressbar(content_frame,length=300,maximum=total,value=done).pack(pady=5)
    for j,step in enumerate(task["microsteps"]):
        var = tk.BooleanVar(value=step["done"])
        cb = tk.Checkbutton(content_frame,text=step["text"],variable=var,command=lambda j=j: toggle_microstep(task_index,j))
        cb.pack(anchor="w")
        tk.Button(content_frame,text="Eliminar",command=lambda j=j: delete_microstep(task_index,j)).pack(anchor="w")
    tk.Button(content_frame,text="Añadir micro-paso",command=lambda:add_microstep(task_index)).pack(pady=5)
    tk.Button(content_frame,text="Borrar tarea",command=lambda:delete_task(task_index)).pack(pady=5)
    tk.Button(content_frame,text="Volver",command=show_tasks).pack(pady=5)

def add_microstep(task_index):
    text = simpledialog.askstring("Nuevo micro-paso","Descripción:")
    if not text: return
    data["tasks"][task_index]["microsteps"].append({"text":text,"done":False})
    save_data(); show_microsteps(task_index)

def toggle_microstep(task_index,step_index):
    data["tasks"][task_index]["microsteps"][step_index]["done"] = not data["tasks"][task_index]["microsteps"][step_index]["done"]
    save_data(); show_microsteps(task_index)

def delete_microstep(task_index,step_index):
    data["tasks"][task_index]["microsteps"].pop(step_index)
    save_data(); show_microsteps(task_index)

def delete_task(task_index):
    if messagebox.askyesno("Confirmar","Borrar tarea?"):
        data["tasks"].pop(task_index); save_data(); show_tasks()

def export_csv():
    filename = filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV files","*.csv")])
    if filename:
        with open(filename,"w",newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Tarea","Nota","Prioridad","MicroPaso","Hecho"])
            for task in data["tasks"]:
                for step in task["microsteps"]:
                    writer.writerow([task["title"],task["note"],task.get("priority","Media"),step["text"],step["done"]])

# ----------- Sección Hoy -----------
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
            timer_label.config(text=f"{mins:02d}:{secs:02d}"); time.sleep(1); t-=1
        timer_label.config(text="¡Tiempo terminado!")
        if messagebox.askyesno("Tiempo terminado","¿Seguir 10 min más?"): countdown(10*60)
    threading.Thread(target=countdown,args=(minutes*60,),daemon=True).start()

# ----------- Sección Ajustes -----------
def show_settings():
    clear_content()
    tk.Label(content_frame,text="Ajustes",font=("Arial",16)).pack(pady=5)
    tk.Button(content_frame,text="Ajustar temporizador",command=set_timer).pack(pady=5)
    tk.Button(content_frame,text="Activar/Desactivar sonido",command=toggle_sound).pack(pady=5)
    tk.Button(content_frame,text="Modo oscuro",command=toggle_dark_mode).pack(pady=5)
    global internet_btn
    internet_btn = tk.Button(content_frame,text="",command=toggle_internet)
    internet_btn.pack(pady=5)
    update_internet_label()

def set_timer():
    val = simpledialog.askinteger("Ajustar temporizador","Minutos:",minvalue=1)
    if val: data["settings"]["timer_minutes"]=val; save_data()

def toggle_sound(): data["settings"]["sound"]=not data["settings"]["sound"]; save_data()

# ----------- Menú lateral -----------
tk.Button(menu_frame,text="Tareas",width=20,command=show_tasks).pack(pady=5)
tk.Button(menu_frame,text="Hoy",width=20,command=show_today).pack(pady=5)
tk.Button(menu_frame,text="Ajustes",width=20,command=show_settings).pack(pady=5)

apply_theme()
show_tasks()
root.mainloop()
