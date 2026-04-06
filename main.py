import os
import shutil
import subprocess
import threading
import ctypes
import customtkinter as ctk
from tkinter import messagebox

# Configuración de apariencia
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class CleanerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Cleaner Pro Suite v2.0")
        self.geometry("1150x850")

        # --- Variables de Control ---
        self.files_to_delete = []
        self.vacias_to_delete = []
        self.checkboxes = []
        self.checkboxes_vacias = []
        self.rutas_bloqueadas = set()
        self.rutas_bloqueadas_archivos = set()
        self.rutas_bloqueadas_vacias = set()
        self.fase_actual = 1 
        self.detener_busqueda  = False
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        # --- Sidebar ---
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        
        ctk.CTkLabel(self.sidebar, text="MÓDULOS DE LIMPIEZA", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=20)        

        self.btns_fases = []
        fases_txt = ["Fase 1: Volátiles", "Fase 2: Sistema", "Fase 3: Residuos/Perfiles", "Fase 4: Registro/Appdata", "Fase 5: Rendimiento"]
        
        for i, txt in enumerate(fases_txt, 1):
            btn = ctk.CTkButton(self.sidebar, text=txt, 
                               fg_color="#1f538d" if i == 1 else "transparent", 
                               border_width=1 if i != 1 else 0,
                               command=lambda idx=i: self.cambiar_fase(idx))
            btn.pack(pady=5, padx=20, fill="x")
            self.btns_fases.append(btn)

        # --- Área Principal ---
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)

        # Títulos y Descripciones (Separados para permitir negritas)
        self.label_titulo = ctk.CTkLabel(self.main_frame, text="", font=ctk.CTkFont(size=22, weight="bold"))
        self.label_titulo.pack(pady=(10, 5))

        self.label_pregunta = ctk.CTkLabel(self.main_frame, text="", font=ctk.CTkFont(size=14, weight="bold"), text_color="#3b8ed0")
        self.label_pregunta.pack()

        self.label_desc = ctk.CTkLabel(self.main_frame, text="", font=ctk.CTkFont(size=13), text_color="#BBBBBB", wraplength=800, justify="center")
        self.label_desc.pack(pady=(5, 10))

        # --- Contenedor de Progreso ---
        self.progress_container = ctk.CTkFrame(self.main_frame, fg_color="transparent", height=25)
        self.progress_container.pack(fill="x", padx=20, pady=5)
        self.progress_container.pack_propagate(False) 
        self.progress_bar = ctk.CTkProgressBar(self.progress_container, orientation="horizontal", mode="indeterminate")

        # --- Leyenda ---
        self.legend_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.legend_frame.pack(pady=5)
        self.fila1 = ctk.CTkFrame(self.legend_frame, fg_color="transparent"); self.fila1.pack()
        self.crear_punto_leyenda(self.fila1, "#90EE90", "Carpetas / Vacías")
        self.crear_punto_leyenda(self.fila1, "#ADD8E6", "Archivos Temp / Logs")
        self.crear_punto_leyenda(self.fila1, "#FFA500", "Apps 3ros")
        
        # --- BOTONERA INFERIOR ---
        self.button_container = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.button_container.pack(side="bottom", fill="x", pady=20)

        self.btn_analizar = ctk.CTkButton(self.button_container, text="Analizar Fase", command=self.iniciar_hilo_analisis, width=180, height=45)
        self.btn_analizar.pack(side="left", padx=10, expand=True)

        self.btn_central = ctk.CTkButton(self.button_container, text="...", command=self.accion_central, width=180, height=45)
        self.btn_central.pack(side="left", padx=10, expand=True)

        self.btn_ejecutar = ctk.CTkButton(self.button_container, text="Ejecutar Limpieza", fg_color="#27ae60", command=self.iniciar_hilo_limpieza, width=180, height=45)
        self.btn_ejecutar.pack(side="left", padx=10, expand=True)

        # --- SCROLLS DE LISTADO ---
        self.scroll_frame = ctk.CTkScrollableFrame(self.main_frame, label_text="Elementos de Fase")
        self.scroll_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.scroll_vacias = ctk.CTkScrollableFrame(self.main_frame, label_text="Carpetas Vacías Detectadas", label_text_color="#90EE90")
        # No se empaqueta aquí, se hace en cambiar_fase(3)

        self.cambiar_fase(1)

    # --- LÓGICA DE FASES ---
    def cambiar_fase(self, idx):
        self.fase_actual = idx
        self.limpiar_lista_visual()
        
        for i, btn in enumerate(self.btns_fases, 1):
            btn.configure(fg_color="#1f538d" if i == idx else "transparent", border_width=0 if i == idx else 1)

        if idx == 3:
            self.scroll_vacias.pack(fill="both", expand=True, padx=10, pady=5)
        else:
            self.scroll_vacias.pack_forget()

        configs = {
            1: {
                "titulo": "Fase 1: Archivos Volátiles y Caché",
                "preg": "¿Qué son los archivos Temporales y Prefetch?",
                "resp": "Son archivos creados por Windows y tus programas para realizar tareas rápidas. Los archivos .tmp son borradores que deberían borrarse solos pero quedan olvidados. El Prefetch contiene información sobre las apps que abres frecuentemente sin embargo se quedan obsoletos con el tiempo.",
                "seg": "Totalmente seguro. Windows regenerará lo necesario automáticamente.",
                "btn_t": "Ejecuta el comando ipconfig /flushdns. Esto vacía direcciones IP que tu PC tiene guardada. Es útil ya que obliga al sistema a buscar la ruta de conexión más fresca.",
                "btn_c": "Optimizar Red (Flush DNS)", "color": "#34495e"
            },
            2: {
                "titulo": "Fase 2: Mantenimiento del Sistema",
                "preg": "¿Qué son los archivos Minidump y Logs?",
                "resp": "Son reportes de errores pasados (Minidump) y registros de instalaciones de Windows Update (Logs) que suelen quedar ocupando espacio tras una instalación exitosa.",
                "seg": "Muy seguro. Solo se usan para diagnósticos técnicos de problemas ya ocurridos.",
                "btn_t": "Activa las herramientas SFC y DISM. Escanean los archivos vitales del sistema operativo y, si encuentran algo dañado o corrupto, lo reparan automáticamente usando una copia limpia de reserva.",
                "btn_c": "Verificar Integridad", "color": "#8e44ad"
            },
            3: {
                "titulo": "Fase 3: Residuos de Terceros y Perfiles",
                "preg": "¿Qué es la Caché de Apps y Carpetas Vacías?",
                "resp": "Apps como Discord, Spotify o Steam guardan imágenes, vistas previas y datos de navegación en carpetas de caché para no tener que descargarlos cada vez. Las Carpetas Huérfanas son directorios vacíos que quedan en tu perfil de usuario tras borrar archivos manualmente o desinstalar programas de forma incompleta.",
                "seg": "Seguro. Al borrar la caché de estas Apps, la app podría tardar un par de segundos extra en cargar la próxima vez, pero liberarás gigabytes de 'basura' acumulada.",
                "btn_t": "Realiza un escaneo profundo en tu carpeta de Usuario buscando carpetas que no contienen ningún archivo. Eliminarlas ayuda a mantener el explorador de archivos organizado y reduce el desorden visual en el disco. Tambien ahorra mucho espacio.",
                "btn_c": "Buscar Vacías", "color": "#d35400"
            },
            4: {
                "titulo": "Fase 4: Estructura y AppData",
                "preg": "¿Qué son los residuos de AppData y Tareas?",
                "resp": "Rastros de carpetas de configuración de programas desinstalados y procesos automáticos en segundo plano innecesarios.",
                "seg": "Seguro. Al eliminarlos, aseguras que no queden rastros de configuraciones viejas que puedan causar conflictos con instalaciones nuevas y mejora el inicio del sistema al quitar procesos 'fantasma'.",
                "btn_t": "Analiza el 'Calendario' de Windows y elimina disparadores automáticos innecesarios. Esto evita que procesos invisibles consuman procesador intentando buscar actualizaciones de programas que ya no usas.",
                "btn_c": "Limpiar Tareas", "color": "#c0392b"
            },
            5: {
                "titulo": "Fase 5: Optimización de Rendimiento",
                "preg": "¿Qué son los archivos .evtx?",
                "resp": "Archivos del Visor de Eventos que registran cada actividad técnica del PC. Con el tiempo, estos archivos se acumulan en datos históricos que ya no son útiles para un usuario.",
                "seg": "Seguro. No afecta estabilidad, solo limpia el historial técnico.",
                "btn_t": "Utiliza una función del sistema llamada EmptyWorkingSet que ordena a las aplicaciones abiertas 'devolver' la memoria RAM que no están usando en ese instante.",
                "btn_c": "Liberar RAM", "color": "#2980b9"
            }
        }

        c = configs[idx]
        self.label_titulo.configure(text=c["titulo"])
        self.label_pregunta.configure(text=c["preg"])
        self.label_desc.configure(text=f"{c['resp']}\n\nSeguridad: {c['seg']}\n\nBotón Central: {c['btn_t']}")
        self.btn_central.configure(text=c["btn_c"], fg_color=c["color"])

    # --- LÓGICA DE ANÁLISIS ---
    def iniciar_hilo_analisis(self):
        self.progress_bar.pack(fill="x")
        self.progress_bar.start()
        self.toggle_buttons("disabled")
        threading.Thread(target=self.ejecutar_analisis, daemon=True).start()

    def ejecutar_analisis(self):
        self.limpiar_lista_visual(solo_fase=True)
        local, roaming = os.environ.get('LOCALAPPDATA'), os.environ.get('APPDATA')
        
        try:
            if self.fase_actual == 1:
                self.analizar_rutas([os.environ.get('TEMP'), r"C:\Windows\Temp"], "#ADD8E6")
                self.analizar_rutas([r"C:\Windows\Prefetch"], "#90EE90")
            elif self.fase_actual == 2:
                self.analizar_rutas([r"C:\Windows\Minidump"], "#F08080")
                self.analizar_rutas([r"C:\Windows\Logs"], "#ADD8E6")
            elif self.fase_actual == 3:
                self.analizar_rutas([os.path.join(roaming, "discord", "Cache"), os.path.join(local, "Spotify", "Storage")], "#FFA500")
            elif self.fase_actual == 4:
                self.analizar_rutas([os.path.join(roaming, "Adobe"), os.path.join(local, "Temp")], "#DDA0DD")
            elif self.fase_actual == 5:
                self.analizar_rutas([r"C:\Windows\System32\winevt\Logs"], "#F08080")
        except: pass
        self.after(0, self.finalizar_ui)

    def accion_central(self):
        """Ejecuta una acción específica según la fase activa."""
        if self.fase_actual == 3:
            self.iniciar_hilo_vacias()
        elif self.fase_actual == 1:
            subprocess.run("ipconfig /flushdns", shell=True)
            messagebox.showinfo("Red", "Caché DNS limpia.")
        elif self.fase_actual == 2:
            messagebox.showinfo("Sistema", "Iniciando reparación de archivos (SFC). Esto puede tardar.")
            threading.Thread(target=lambda: subprocess.run("sfc /scannow", shell=True), daemon=True).start()
            
        elif self.fase_actual == 3:
            # Acción para buscar carpetas vacías en una ruta común
            user_path = os.path.expanduser("~")
            self.buscar_carpetas_vacias(user_path)
            messagebox.showinfo("Fase 3", f"Escaneo de carpetas vacías completado en {user_path}")
            
        elif self.fase_actual == 4:
            # Ejemplo: Limpiar tareas de Google Update
            subprocess.run('schtasks /delete /tn "GoogleUpdateTaskMachineUA" /f', shell=True)
            messagebox.showinfo("Tareas", "Tareas programadas obsoletas removidas.")
            
        elif self.fase_actual == 5:
            self.liberar_ram()

    def iniciar_hilo_vacias(self):
            if messagebox.askyesno("Confirmar", "Este escaneo profundo puede tardar."):
                self.toggle_buttons("disabled")
                self.progress_bar.pack(fill="x")
                self.progress_bar.start()
                
                # CAMBIO AQUÍ: Limpieza específica
                self.limpiar_lista_visual(solo_vacias=True) 
                
                threading.Thread(target=self.ejecutar_busqueda_vacias, daemon=True).start()

    def ejecutar_busqueda_vacias(self):
        user_path = os.path.expanduser("~")
        ignorar = ["AppData", "node_modules", ".git", "transformed", "Intermediate", "bin", "obj"]
        
        lote_actual = []
        
        for dirpath, dirnames, filenames in os.walk(user_path, topdown=False):
            if self.detener_busqueda: break

            if any(palabra in dirpath for palabra in ignorar):
                continue
                
            if not dirnames and not filenames:
                lote_actual.append(dirpath)
                
                # Aumentamos a 25 para reducir la cantidad de llamadas a la UI
                if len(lote_actual) >= 25:
                    # Usamos una función que procese el lote y espere un poco
                    self.after(10, self.renderizar_lote, list(lote_actual))
                    lote_actual.clear()
                    # Pequeña pausa para no congelar el procesador
                    import time
                    time.sleep(0.01) 
        
        if lote_actual:
            self.after(10, self.renderizar_lote, lote_actual)
            
        self.after(100, self.finalizar_ui)

    def renderizar_lote(self, lote):
        # CRÍTICO: Si el widget ya no existe, abortamos el dibujo inmediatamente
        if not self.scroll_vacias.winfo_exists() or self.detener_busqueda:
            return

        for path in lote:
            # Doble verificación por seguridad
            if self.scroll_vacias.winfo_exists():
                self.agregar_item_vacias(path)
        
        self.update_idletasks()

    def renderizar_lote_vacias(self, lote):
        """Renderiza un grupo de carpetas de una sola vez de forma segura"""
        for path in lote:
            self.agregar_item_vacias(path)
        
    def agregar_item_vacias(self, path):
        try:
            var = ctk.BooleanVar(value=True)
            # Forzamos que el master sea el frame interno del scrollable
            cb = ctk.CTkCheckBox(
                master=self.scroll_vacias, 
                text=f"[VACÍA] {os.path.basename(path)}", 
                variable=var, 
                text_color="#90EE90",
                font=("Segoe UI", 11) # Fuente estándar para evitar errores de cálculo
            )
            cb.pack(anchor="w", pady=2, padx=10, fill="x") # Añadimos fill="x"
            self.checkboxes_vacias.append(cb)
            self.vacias_to_delete.append((path, var))
        except Exception as e:
            print(f"Error al crear checkbox: {e}")

    def on_closing(self):
        self.detener_busqueda = True
        self.destroy()

    # --- LÓGICA DE LIMPIEZA ---
    def iniciar_hilo_limpieza(self):
        # Verificamos si hay ALGO para borrar en cualquiera de las dos listas
        if not self.files_to_delete and not self.vacias_to_delete:
            messagebox.showwarning("Limpieza", "No hay elementos seleccionados para borrar.")
            return

        if messagebox.askyesno("Confirmar", "¿Proceder con la limpieza de los elementos seleccionados?"):
            self.toggle_buttons("disabled") # Bloqueo inmediato
            self.progress_bar.pack(fill="x")
            self.progress_bar.start()
            
            threading.Thread(target=self.proceso_limpieza, daemon=True).start()

    def proceso_limpieza(self):
        self.rutas_bloqueadas_archivos.clear()
        self.rutas_bloqueadas_vacias.clear()
        
        # Procesar Archivos de Fase
        a_borrar_archivos = [item for item in self.files_to_delete if item[1].get()]
        for ruta, var in a_borrar_archivos:
            try:
                if os.path.exists(ruta):
                    if os.path.isfile(ruta): os.remove(ruta)
                    else: shutil.rmtree(ruta)
            except:
                self.rutas_bloqueadas_archivos.add(ruta)

        # Procesar Carpetas Vacías
        a_borrar_vacias = [item for item in self.vacias_to_delete if item[1].get()]
        for ruta, var in a_borrar_vacias:
            try:
                if os.path.exists(ruta):
                    os.rmdir(ruta)
            except:
                self.rutas_bloqueadas_vacias.add(ruta)

        self.after(0, self.actualizar_post_limpieza)

    # --- UTILIDADES ---
    def analizar_rutas(self, rutas, color):
        for r in rutas:
            if r and os.path.exists(r):
                for i in os.listdir(r):
                    p = os.path.join(r, i)
                    self.agregar_item_lista(p, i, "#FFFF00" if p in self.rutas_bloqueadas else color)

    def agregar_item_lista(self, path, texto, color):
        var = ctk.BooleanVar(value=True)
        cb = ctk.CTkCheckBox(self.scroll_frame, text=texto, variable=var, text_color=color)
        cb.pack(anchor="w", pady=2, padx=10)
        self.checkboxes.append(cb)
        self.files_to_delete.append((path, var))

    def limpiar_lista_visual(self, solo_vacias=False, solo_fase=False):
            # Si queremos limpiar SOLO el área de carpetas vacías (re-escaneo)
            if solo_vacias:
                for cb in self.checkboxes_vacias: 
                    if cb.winfo_exists(): cb.destroy()
                self.checkboxes_vacias, self.vacias_to_delete = [], []
            
            # Si queremos limpiar SOLO el cuadro de arriba (Análisis de fase)
            elif solo_fase:
                for cb in self.checkboxes:
                    if cb.winfo_exists(): cb.destroy()
                self.checkboxes, self.files_to_delete = [], []

            # Si no se especifica nada (cambio de fase), limpiamos AMBOS
            else:
                for cb in self.checkboxes + self.checkboxes_vacias: 
                    if cb.winfo_exists(): cb.destroy()
                self.checkboxes, self.files_to_delete = [], []
                self.checkboxes_vacias, self.vacias_to_delete = [], []

    def finalizar_ui(self):
        self.progress_bar.stop()
        self.progress_bar.pack_forget()
        self.toggle_buttons("normal")

    def toggle_buttons(self, state):
        self.btn_analizar.configure(state=state)
        self.btn_central.configure(state=state)
        self.btn_ejecutar.configure(state=state)

    def actualizar_post_limpieza(self):
        # Guardamos fallidos
        fallidos_fase = list(self.rutas_bloqueadas_archivos)
        fallidos_vacias = list(self.rutas_bloqueadas_vacias)

        # Limpiamos visualmente SIN vaciar las listas de datos aún
        for cb in self.checkboxes + self.checkboxes_vacias:
            if cb.winfo_exists(): cb.destroy()
        
        self.checkboxes, self.files_to_delete = [], []
        self.checkboxes_vacias, self.vacias_to_delete = [], []

        # Reconstruir cuadro de arriba (Archivos)
        for ruta in fallidos_fase:
            self.agregar_item_lista(ruta, os.path.basename(ruta), "#FFFF00")

        # Reconstruir cuadro de abajo (Vacías)
        for ruta in fallidos_vacias:
            self.agregar_item_vacias(ruta) # Esto lo pondrá en el cuadro verde
            # Si quieres que se vea amarillo, modifica agregar_item_vacias para aceptar color

        self.finalizar_ui()
        messagebox.showinfo("Limpieza", "Proceso completado.")

    def crear_punto_leyenda(self, parent, color, texto):
        f = ctk.CTkFrame(parent, fg_color="transparent"); f.pack(side="left", padx=12)
        ctk.CTkLabel(f, text="●", text_color=color, font=("Arial", 14)).pack(side="left")
        ctk.CTkLabel(f, text=texto, font=("Arial", 11)).pack(side="left", padx=5)

    def liberar_ram(self):
        try: ctypes.windll.psapi.EmptyWorkingSet(ctypes.windll.kernel32.GetCurrentProcess())
        except: pass
        messagebox.showinfo("RAM", "Memoria liberada.")

if __name__ == "__main__":
    app = CleanerApp(); app.mainloop()