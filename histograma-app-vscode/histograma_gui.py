from pathlib import Path
from tkinter import BOTH, DISABLED, END, LEFT, NORMAL, RIGHT, TOP, X, filedialog, messagebox
import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np
from PIL import Image, ImageTk

from histograma_app import (
    MAX_NIVEL,
    calcular_histograma,
    cargar_imagen,
    ecualizar_histograma,
    expandir_histograma,
    guardar_imagen,
    niveles_a_uint8,
)


COLOR_BG = "#101820"
COLOR_PANEL = "#17242d"
COLOR_PANEL_2 = "#1e303a"
COLOR_TEXT = "#eef6f7"
COLOR_MUTED = "#9eb4ba"
COLOR_ACCENT = "#2fb7b3"
COLOR_ACCENT_DARK = "#188c8a"
COLOR_WARNING = "#f0b35b"
COLOR_BORDER = "#2a424c"


class HistogramaGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Procesamiento de Histogramas")
        self.geometry("1180x760")
        self.minsize(1000, 680)
        self.configure(bg=COLOR_BG)

        self.ruta_cargada = ""
        self.imagen_original = None
        self.imagen_procesada = None
        self.operacion_actual = ""
        self.preview_original = None
        self.preview_procesada = None
        self.canvas_hist = None

        self._configurar_estilos()
        self._crear_interfaz()
        self._actualizar_estado_inicial()

    def _configurar_estilos(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("Main.TFrame", background=COLOR_BG)
        style.configure("Panel.TFrame", background=COLOR_PANEL, borderwidth=0)
        style.configure("Soft.TFrame", background=COLOR_PANEL_2, borderwidth=0)
        style.configure(
            "Title.TLabel",
            background=COLOR_BG,
            foreground=COLOR_TEXT,
            font=("Avenir Next", 24, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background=COLOR_BG,
            foreground=COLOR_MUTED,
            font=("Avenir Next", 12),
        )
        style.configure(
            "PanelTitle.TLabel",
            background=COLOR_PANEL,
            foreground=COLOR_TEXT,
            font=("Avenir Next", 13, "bold"),
        )
        style.configure(
            "CardTitle.TLabel",
            background=COLOR_PANEL_2,
            foreground=COLOR_TEXT,
            font=("Avenir Next", 12, "bold"),
        )
        style.configure(
            "Body.TLabel",
            background=COLOR_PANEL,
            foreground=COLOR_MUTED,
            font=("Avenir Next", 11),
        )
        style.configure(
            "Value.TLabel",
            background=COLOR_PANEL,
            foreground=COLOR_TEXT,
            font=("Avenir Next", 11, "bold"),
        )
        style.configure(
            "Accent.TButton",
            background=COLOR_ACCENT,
            foreground="#071314",
            borderwidth=0,
            focusthickness=0,
            font=("Avenir Next", 11, "bold"),
            padding=(14, 10),
        )
        style.map(
            "Accent.TButton",
            background=[("active", "#48d2cd"), ("disabled", "#335156")],
            foreground=[("disabled", "#8fa2a6")],
        )
        style.configure(
            "Ghost.TButton",
            background=COLOR_PANEL_2,
            foreground=COLOR_TEXT,
            borderwidth=0,
            focusthickness=0,
            font=("Avenir Next", 11),
            padding=(14, 10),
        )
        style.map(
            "Ghost.TButton",
            background=[("active", "#27434d"), ("disabled", "#18272e")],
            foreground=[("disabled", "#6d8388")],
        )
        style.configure(
            "TSpinbox",
            fieldbackground="#edf7f8",
            bordercolor=COLOR_BORDER,
            arrowsize=14,
            padding=4,
        )

    def _crear_interfaz(self):
        contenedor = ttk.Frame(self, style="Main.TFrame", padding=24)
        contenedor.pack(fill=BOTH, expand=True)

        self._crear_encabezado(contenedor)

        cuerpo = ttk.Frame(contenedor, style="Main.TFrame")
        cuerpo.pack(fill=BOTH, expand=True, pady=(18, 0))

        self.sidebar = ttk.Frame(cuerpo, style="Panel.TFrame", padding=18)
        self.sidebar.pack(side=LEFT, fill="y")

        self.area_trabajo = ttk.Frame(cuerpo, style="Main.TFrame")
        self.area_trabajo.pack(side=RIGHT, fill=BOTH, expand=True, padx=(18, 0))

        self._crear_panel_controles()
        self._crear_area_visual()

    def _crear_encabezado(self, parent):
        header = ttk.Frame(parent, style="Main.TFrame")
        header.pack(fill=X)

        textos = ttk.Frame(header, style="Main.TFrame")
        textos.pack(side=LEFT, fill=X, expand=True)

        ttk.Label(textos, text="Procesamiento de Histogramas", style="Title.TLabel").pack(
            anchor="w"
        )
        ttk.Label(
            textos,
            text="Carga imagenes en escala de grises, ecualiza, expande contraste y compara histogramas.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(4, 0))

        estado = ttk.Frame(header, style="Panel.TFrame", padding=(14, 10))
        estado.pack(side=RIGHT)
        self.estado_label = ttk.Label(
            estado,
            text="Sin imagen",
            style="Value.TLabel",
        )
        self.estado_label.pack()

    def _crear_panel_controles(self):
        ttk.Label(self.sidebar, text="Archivo", style="PanelTitle.TLabel").pack(anchor="w")
        ttk.Button(
            self.sidebar,
            text="Cargar imagen",
            style="Accent.TButton",
            command=self.cargar_archivo,
        ).pack(fill=X, pady=(10, 8))

        self.archivo_label = ttk.Label(
            self.sidebar,
            text="No hay archivo cargado",
            style="Body.TLabel",
            wraplength=250,
        )
        self.archivo_label.pack(anchor="w", pady=(0, 20))

        separador_1 = tk.Frame(self.sidebar, height=1, bg=COLOR_BORDER)
        separador_1.pack(fill=X, pady=(0, 20))

        ttk.Label(self.sidebar, text="Operaciones", style="PanelTitle.TLabel").pack(anchor="w")
        self.btn_histograma = ttk.Button(
            self.sidebar,
            text="Mostrar histograma",
            style="Ghost.TButton",
            command=self.mostrar_histograma_original,
        )
        self.btn_histograma.pack(fill=X, pady=(10, 8))

        self.btn_ecualizar = ttk.Button(
            self.sidebar,
            text="Ecualizar histograma",
            style="Ghost.TButton",
            command=self.aplicar_ecualizacion,
        )
        self.btn_ecualizar.pack(fill=X, pady=8)

        expansion = ttk.Frame(self.sidebar, style="Panel.TFrame")
        expansion.pack(fill=X, pady=(14, 8))
        ttk.Label(expansion, text="Expansion", style="PanelTitle.TLabel").pack(anchor="w")

        rango = ttk.Frame(expansion, style="Panel.TFrame")
        rango.pack(fill=X, pady=(10, 8))

        ttk.Label(rango, text="Min", style="Body.TLabel").pack(side=LEFT)
        self.min_var = tk.IntVar(value=0)
        self.min_spin = ttk.Spinbox(
            rango,
            from_=0,
            to=MAX_NIVEL,
            width=4,
            textvariable=self.min_var,
            justify="center",
        )
        self.min_spin.pack(side=LEFT, padx=(8, 14))

        ttk.Label(rango, text="Max", style="Body.TLabel").pack(side=LEFT)
        self.max_var = tk.IntVar(value=MAX_NIVEL)
        self.max_spin = ttk.Spinbox(
            rango,
            from_=0,
            to=MAX_NIVEL,
            width=4,
            textvariable=self.max_var,
            justify="center",
        )
        self.max_spin.pack(side=LEFT, padx=(8, 0))

        self.btn_expandir = ttk.Button(
            self.sidebar,
            text="Expandir contraste",
            style="Ghost.TButton",
            command=self.aplicar_expansion,
        )
        self.btn_expandir.pack(fill=X, pady=(4, 20))

        separador_2 = tk.Frame(self.sidebar, height=1, bg=COLOR_BORDER)
        separador_2.pack(fill=X, pady=(0, 20))

        ttk.Label(self.sidebar, text="Salida", style="PanelTitle.TLabel").pack(anchor="w")
        self.btn_guardar = ttk.Button(
            self.sidebar,
            text="Guardar imagen",
            style="Accent.TButton",
            command=self.guardar_resultado,
        )
        self.btn_guardar.pack(fill=X, pady=(10, 8))

        self.detalle_label = ttk.Label(
            self.sidebar,
            text="Carga una imagen para comenzar.",
            style="Body.TLabel",
            wraplength=250,
        )
        self.detalle_label.pack(anchor="w", pady=(8, 0))

    def _crear_area_visual(self):
        preview = ttk.Frame(self.area_trabajo, style="Main.TFrame")
        preview.pack(fill=BOTH, expand=True)

        self.card_original = self._crear_card_imagen(preview, "Imagen original")
        self.card_original.pack(side=LEFT, fill=BOTH, expand=True, padx=(0, 9))

        self.card_procesada = self._crear_card_imagen(preview, "Resultado")
        self.card_procesada.pack(side=RIGHT, fill=BOTH, expand=True, padx=(9, 0))

        hist_card = ttk.Frame(self.area_trabajo, style="Panel.TFrame", padding=14)
        hist_card.pack(fill=BOTH, expand=True, pady=(18, 0))

        ttk.Label(hist_card, text="Histogramas", style="PanelTitle.TLabel").pack(anchor="w")
        self.hist_container = tk.Frame(hist_card, bg=COLOR_PANEL)
        self.hist_container.pack(fill=BOTH, expand=True, pady=(8, 0))

        self._dibujar_histogramas(None, None, "Carga una imagen para ver su histograma")

    def _crear_card_imagen(self, parent, titulo: str):
        card = ttk.Frame(parent, style="Panel.TFrame", padding=14)

        ttk.Label(card, text=titulo, style="PanelTitle.TLabel").pack(anchor="w")
        marco = tk.Frame(
            card,
            bg=COLOR_PANEL_2,
            highlightbackground=COLOR_BORDER,
            highlightthickness=1,
        )
        marco.pack(fill=BOTH, expand=True, pady=(10, 0))

        label = tk.Label(
            marco,
            text="Sin imagen",
            bg=COLOR_PANEL_2,
            fg=COLOR_MUTED,
            font=("Avenir Next", 13),
        )
        label.pack(fill=BOTH, expand=True)

        if titulo == "Imagen original":
            self.imagen_original_label = label
        else:
            self.imagen_procesada_label = label

        return card

    def _actualizar_estado_inicial(self):
        self._set_botones_imagen(False)
        self.btn_guardar.configure(state=DISABLED)

    def _set_botones_imagen(self, activo: bool):
        estado = NORMAL if activo else DISABLED
        self.btn_histograma.configure(state=estado)
        self.btn_ecualizar.configure(state=estado)
        self.btn_expandir.configure(state=estado)

    def cargar_archivo(self):
        ruta = filedialog.askopenfilename(
            title="Selecciona una imagen en escala de grises",
            filetypes=[
                ("Imagenes", "*.jpg *.jpeg *.png"),
                ("JPEG", "*.jpg *.jpeg"),
                ("PNG", "*.png"),
                ("Todos los archivos", "*.*"),
            ],
        )
        if not ruta:
            return

        imagen = cargar_imagen(ruta)
        if imagen is None:
            messagebox.showerror(
                "No se pudo cargar",
                "La imagen debe existir y estar en escala de grises.",
            )
            return

        self.ruta_cargada = ruta
        self.imagen_original = imagen
        self.imagen_procesada = None
        self.operacion_actual = ""

        h, w = imagen.shape
        self.archivo_label.configure(text=f"{Path(ruta).name}\n{w} x {h} px")
        self.estado_label.configure(text="Imagen cargada")
        self.detalle_label.configure(text="Elige una operacion para procesar la imagen.")
        self._set_botones_imagen(True)
        self.btn_guardar.configure(state=DISABLED)

        self._mostrar_imagen(self.imagen_original_label, imagen, procesada=False)
        self._limpiar_resultado()
        self._dibujar_histogramas(calcular_histograma(imagen), None, "Histograma original")

    def mostrar_histograma_original(self):
        if self.imagen_original is None:
            return
        self._dibujar_histogramas(
            calcular_histograma(self.imagen_original),
            None,
            "Histograma original",
        )
        self.detalle_label.configure(text="Histograma original calculado en 8 niveles.")

    def aplicar_ecualizacion(self):
        if self.imagen_original is None:
            return

        self.imagen_procesada = ecualizar_histograma(self.imagen_original)
        self.operacion_actual = "Ecualizacion"
        self._mostrar_resultado()

    def aplicar_expansion(self):
        if self.imagen_original is None:
            return

        min_s = self._leer_entero(self.min_var.get(), 0)
        max_s = self._leer_entero(self.max_var.get(), MAX_NIVEL)

        if min_s >= max_s:
            messagebox.showwarning(
                "Rango invalido",
                "El valor minimo debe ser menor que el valor maximo.",
            )
            return

        self.imagen_procesada = expandir_histograma(self.imagen_original, min_s, max_s)
        self.operacion_actual = f"Expansion ({min_s}-{max_s})"
        self._mostrar_resultado()

    def guardar_resultado(self):
        if self.imagen_procesada is None:
            return

        sufijo = "ecualizada" if "ecual" in self.operacion_actual.lower() else "expandida"
        ruta_sugerida = Path(self.ruta_cargada).with_name(
            f"{Path(self.ruta_cargada).stem}_{sufijo}.jpg"
        )
        destino = filedialog.asksaveasfilename(
            title="Guardar imagen procesada",
            initialfile=ruta_sugerida.name,
            defaultextension=".jpg",
            filetypes=[("JPEG", "*.jpg"), ("PNG", "*.png"), ("Todos", "*.*")],
        )
        if not destino:
            return

        destino_path = Path(destino)
        if destino_path.suffix.lower() == ".png":
            Image.fromarray(niveles_a_uint8(self.imagen_procesada)).save(destino_path, "PNG")
        else:
            temporal = guardar_imagen(self.imagen_procesada, self.ruta_cargada, sufijo)
            Path(temporal).replace(destino_path)

        self.detalle_label.configure(text=f"Imagen guardada en:\n{destino_path}")
        messagebox.showinfo("Guardado listo", f"Imagen guardada:\n{destino_path}")

    def _mostrar_resultado(self):
        self._mostrar_imagen(self.imagen_procesada_label, self.imagen_procesada, procesada=True)
        self._dibujar_histogramas(
            calcular_histograma(self.imagen_original),
            calcular_histograma(self.imagen_procesada),
            self.operacion_actual,
        )
        self.estado_label.configure(text=self.operacion_actual)
        self.detalle_label.configure(text=f"Operacion aplicada: {self.operacion_actual}")
        self.btn_guardar.configure(state=NORMAL)

    def _limpiar_resultado(self):
        self.imagen_procesada_label.configure(
            image="",
            text="Sin resultado",
            bg=COLOR_PANEL_2,
            fg=COLOR_MUTED,
        )
        self.preview_procesada = None

    def _mostrar_imagen(self, label: tk.Label, imagen: np.ndarray, procesada: bool):
        imagen_uint8 = niveles_a_uint8(imagen) if procesada else imagen
        pil = Image.fromarray(imagen_uint8).convert("L")
        pil.thumbnail((440, 260), Image.Resampling.LANCZOS)
        foto = ImageTk.PhotoImage(pil)
        label.configure(image=foto, text="")

        if procesada:
            self.preview_procesada = foto
        else:
            self.preview_original = foto

    def _dibujar_histogramas(self, hist_original, hist_procesado, titulo: str):
        for child in self.hist_container.winfo_children():
            child.destroy()

        fig = Figure(figsize=(8, 3), dpi=110, facecolor=COLOR_PANEL)
        if hist_procesado is None:
            ax = fig.add_subplot(111)
            self._configurar_eje_histograma(ax, titulo)
            if hist_original is not None:
                ax.bar(range(8), hist_original, color=COLOR_ACCENT, width=0.58)
            else:
                ax.text(
                    0.5,
                    0.5,
                    titulo,
                    ha="center",
                    va="center",
                    color=COLOR_MUTED,
                    fontsize=12,
                    transform=ax.transAxes,
                )
        else:
            ax1 = fig.add_subplot(121)
            ax2 = fig.add_subplot(122)
            self._configurar_eje_histograma(ax1, "Original")
            self._configurar_eje_histograma(ax2, titulo)
            ax1.bar(range(8), hist_original, color="#68aeb8", width=0.58)
            ax2.bar(range(8), hist_procesado, color=COLOR_ACCENT, width=0.58)

        fig.tight_layout(pad=1.8)
        self.canvas_hist = FigureCanvasTkAgg(fig, master=self.hist_container)
        self.canvas_hist.draw()
        self.canvas_hist.get_tk_widget().pack(fill=BOTH, expand=True)

    def _configurar_eje_histograma(self, ax, titulo: str):
        ax.set_facecolor(COLOR_PANEL)
        ax.set_title(titulo, color=COLOR_TEXT, fontsize=10, fontweight="bold")
        ax.set_xlabel("Nivel 0-7", color=COLOR_MUTED, fontsize=8)
        ax.set_ylabel("Frecuencia", color=COLOR_MUTED, fontsize=8)
        ax.set_xlim(-0.5, 7.5)
        ax.set_xticks(range(8))
        ax.tick_params(colors=COLOR_MUTED, labelsize=8)
        ax.grid(axis="y", linestyle="--", alpha=0.25, color="#d6eef0")
        for spine in ax.spines.values():
            spine.set_color(COLOR_BORDER)

    def _leer_entero(self, valor, default: int) -> int:
        try:
            return max(0, min(MAX_NIVEL, int(valor)))
        except (TypeError, ValueError):
            return default


if __name__ == "__main__":
    app = HistogramaGUI()
    app.mainloop()
