import argparse
import os
from pathlib import Path
from typing import Optional, Tuple

import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np
from PIL import Image


NIVELES = 8
MAX_NIVEL = NIVELES - 1


def cuantizar_8_niveles(imagen: np.ndarray) -> np.ndarray:
    """Convierte una imagen 0-255 a niveles 0-7 sin volver a cuantizar si ya esta en 0-7."""
    if imagen.size == 0:
        raise ValueError("La imagen esta vacia.")

    if imagen.max() <= MAX_NIVEL:
        return imagen.astype(np.uint8)

    img_cuant = np.floor(imagen.astype(np.float64) / 256 * NIVELES).astype(np.uint8)
    return np.clip(img_cuant, 0, MAX_NIVEL)


def niveles_a_uint8(imagen_8_niveles: np.ndarray) -> np.ndarray:
    return np.round(imagen_8_niveles.astype(np.float64) * (255 / MAX_NIVEL)).astype(np.uint8)


def cargar_imagen(ruta: str) -> Optional[np.ndarray]:
    ruta_path = Path(ruta).expanduser()

    if ruta_path.is_dir():
        print("  [!] La ruta ingresada es una carpeta, no un archivo.")
        print("      Debes incluir el nombre del archivo al final.")
        return None

    if ruta_path.suffix.lower() not in (".jpg", ".jpeg", ".png"):
        print(f"  [!] Formato no valido: '{ruta_path.suffix}'. Usa .jpg, .jpeg o .png")
        return None

    if not ruta_path.is_file():
        print(f"  [!] Archivo no encontrado: '{ruta_path}'")
        return None

    try:
        img = Image.open(ruta_path)
    except OSError as exc:
        print(f"  [!] No se pudo abrir la imagen: {exc}")
        return None

    if img.mode != "L":
        if img.mode in ("RGB", "RGBA"):
            arr = np.array(img.convert("RGB"))
            if not (
                np.array_equal(arr[:, :, 0], arr[:, :, 1])
                and np.array_equal(arr[:, :, 1], arr[:, :, 2])
            ):
                print("  [!] La imagen no esta en escala de grises.")
                print("      Convierte la imagen a escala de grises antes de usarla.")
                return None
            img = img.convert("L")
        else:
            img = img.convert("L")

    return np.array(img, dtype=np.uint8)


def seleccionar_imagen() -> str:
    print()
    print("  Escribe la ruta de la imagen.")
    print("  Tip: puedes arrastrar el archivo desde el explorador a la terminal de VS Code.")
    ruta = input("  Ruta [Enter para abrir selector si esta disponible]: ").strip().strip('"').strip("'")

    if ruta:
        return ruta

    try:
        from tkinter import Tk, filedialog

        root = Tk()
        root.withdraw()
        seleccion = filedialog.askopenfilename(
            title="Selecciona una imagen",
            filetypes=[
                ("Imagenes", "*.jpg *.jpeg *.png"),
                ("JPEG", "*.jpg *.jpeg"),
                ("PNG", "*.png"),
                ("Todos", "*.*"),
            ],
        )
        root.destroy()
        return seleccion
    except Exception:
        return ""


def calcular_histograma(imagen: np.ndarray) -> np.ndarray:
    img_cuant = cuantizar_8_niveles(imagen)
    hist = np.zeros(NIVELES, dtype=np.int64)
    for valor in range(NIVELES):
        hist[valor] = np.sum(img_cuant == valor)
    return hist


def mostrar_histograma(hist: np.ndarray, titulo: str, ax, color="#01696f"):
    ax.bar(range(NIVELES), hist, color=color, alpha=0.75, width=0.6)
    ax.set_title(titulo, fontsize=10, fontweight="bold")
    ax.set_xlabel("Nivel de gris (0-7)", fontsize=8)
    ax.set_ylabel("Frecuencia", fontsize=8)
    ax.set_xlim(-0.5, MAX_NIVEL + 0.5)
    ax.set_xticks(range(NIVELES))
    ax.grid(axis="y", linestyle="--", alpha=0.4)


def mostrar_o_cerrar_figura(fig):
    if plt.get_backend().lower() == "agg":
        plt.close(fig)
    else:
        plt.show()


def ecualizar_histograma(imagen: np.ndarray) -> np.ndarray:
    img_cuant = cuantizar_8_niveles(imagen)
    hist = calcular_histograma(img_cuant)
    total_pixeles = img_cuant.size
    cdf = np.cumsum(hist)
    mapa = np.round(MAX_NIVEL * cdf / total_pixeles).astype(np.uint8)
    return mapa[img_cuant]


def expandir_histograma(
    imagen: np.ndarray,
    min_salida: int = 0,
    max_salida: int = MAX_NIVEL,
) -> np.ndarray:
    img_cuant = cuantizar_8_niveles(imagen)
    i_min = int(img_cuant.min())
    i_max = int(img_cuant.max())

    if i_max == i_min:
        print("  [!] La imagen tiene un solo nivel de gris. No se puede expandir.")
        return img_cuant.copy()

    min_s = max(0, min(MAX_NIVEL, min_salida))
    max_s = max(0, min(MAX_NIVEL, max_salida))

    resultado = (
        (img_cuant.astype(np.float64) - i_min)
        / (i_max - i_min)
        * (max_s - min_s)
        + min_s
    )
    return np.clip(resultado, min_s, max_s).astype(np.uint8)


def mostrar_resultados(
    img_original: np.ndarray,
    img_procesada: np.ndarray,
    operacion: str,
    ruta_figura: Optional[str] = None,
):
    hist_orig = calcular_histograma(img_original)
    hist_proc = calcular_histograma(img_procesada)

    fig = plt.figure(figsize=(13, 6))
    fig.suptitle(f"Procesamiento: {operacion}", fontsize=13, fontweight="bold", y=0.98)

    gs = gridspec.GridSpec(2, 2, hspace=0.45, wspace=0.35)
    ax_img_orig = fig.add_subplot(gs[0, 0])
    ax_hist_orig = fig.add_subplot(gs[1, 0])
    ax_img_proc = fig.add_subplot(gs[0, 1])
    ax_hist_proc = fig.add_subplot(gs[1, 1])

    ax_img_orig.imshow(img_original, cmap="gray", vmin=0, vmax=255)
    ax_img_orig.set_title("Imagen Original", fontsize=10, fontweight="bold")
    ax_img_orig.axis("off")

    ax_img_proc.imshow(niveles_a_uint8(img_procesada), cmap="gray", vmin=0, vmax=255)
    ax_img_proc.set_title(f"Imagen {operacion}", fontsize=10, fontweight="bold")
    ax_img_proc.axis("off")

    mostrar_histograma(hist_orig, "Histograma Original", ax_hist_orig, color="#4f98a3")
    mostrar_histograma(hist_proc, f"Histograma {operacion}", ax_hist_proc, color="#01696f")

    if ruta_figura:
        fig.savefig(ruta_figura, dpi=150, bbox_inches="tight")
        print(f"  Figura guardada: {ruta_figura}")

    mostrar_o_cerrar_figura(fig)


def guardar_imagen(imagen: np.ndarray, ruta_original: str, sufijo: str) -> str:
    ruta = Path(ruta_original)
    nueva_ruta = ruta.with_name(f"{ruta.stem}_{sufijo}.jpg")
    Image.fromarray(niveles_a_uint8(imagen)).save(nueva_ruta, "JPEG", quality=95)
    return str(nueva_ruta)


def banner():
    print("=" * 60)
    print("   PROCESAMIENTO DE HISTOGRAMAS - Imagenes Escala de Grises")
    print("=" * 60)


def menu_expansion() -> Tuple[int, int]:
    print()
    print("  Expansion - define el rango de salida (0-7):")
    try:
        min_s = int(input("    Valor minimo [0-7, default=0]: ").strip() or "0")
        max_s = int(input("    Valor maximo [0-7, default=7]: ").strip() or "7")
    except ValueError:
        print("  [!] Valores invalidos. Se usara (0-7).")
        return 0, MAX_NIVEL

    min_s = max(0, min(MAX_NIVEL, min_s))
    max_s = max(0, min(MAX_NIVEL, max_s))

    if min_s >= max_s:
        print("  [!] Rango invalido. Se usara (0, 7).")
        return 0, MAX_NIVEL

    return min_s, max_s


def run():
    imagen_original = None
    imagen_procesada = None
    ruta_cargada = ""
    operacion_actual = ""

    while True:
        banner()

        if imagen_original is not None:
            h, w = imagen_original.shape
            print(f"\n  Imagen cargada : {Path(ruta_cargada).name}  ({w}x{h} px)")
        else:
            print("\n  [Sin imagen cargada]")

        if imagen_procesada is not None:
            print(f"  Ultima operacion: {operacion_actual}")

        print()
        print("  [1]  Cargar imagen (.jpg/.jpeg/.png)")
        print("  [2]  Mostrar histograma de la imagen cargada")
        print("  [3]  Ecualizar histograma")
        print("  [4]  Expandir histograma")
        print("  [5]  Guardar imagen procesada")
        print("  [0]  Salir")
        print()

        opcion = input("  Selecciona una opcion: ").strip()

        if opcion == "1":
            ruta = seleccionar_imagen()
            if not ruta:
                print("  [!] No se selecciono ningun archivo.")
                continue

            resultado = cargar_imagen(ruta)
            if resultado is not None:
                imagen_original = resultado
                imagen_procesada = None
                operacion_actual = ""
                ruta_cargada = ruta
                print(
                    f"\n  Imagen cargada correctamente "
                    f"({imagen_original.shape[1]}x{imagen_original.shape[0]} px)"
                )

        elif opcion == "2":
            if imagen_original is None:
                print("\n  [!] Primero carga una imagen (opcion 1).")
            else:
                hist = calcular_histograma(imagen_original)
                fig, axes = plt.subplots(1, 2, figsize=(12, 4))
                axes[0].imshow(imagen_original, cmap="gray", vmin=0, vmax=255)
                axes[0].set_title("Imagen Original")
                axes[0].axis("off")
                mostrar_histograma(hist, "Histograma Original (0-7)", axes[1])
                plt.tight_layout()
                mostrar_o_cerrar_figura(fig)

        elif opcion == "3":
            if imagen_original is None:
                print("\n  [!] Primero carga una imagen (opcion 1).")
            else:
                print("\n  Aplicando ecualizacion...")
                imagen_procesada = ecualizar_histograma(imagen_original)
                operacion_actual = "Ecualizacion"
                mostrar_resultados(imagen_original, imagen_procesada, operacion_actual)

        elif opcion == "4":
            if imagen_original is None:
                print("\n  [!] Primero carga una imagen (opcion 1).")
            else:
                min_s, max_s = menu_expansion()
                print(f"\n  Aplicando expansion [{min_s}, {max_s}]...")
                imagen_procesada = expandir_histograma(imagen_original, min_s, max_s)
                operacion_actual = f"Expansion ({min_s}-{max_s})"
                mostrar_resultados(imagen_original, imagen_procesada, operacion_actual)

        elif opcion == "5":
            if imagen_procesada is None:
                print("\n  [!] No hay imagen procesada. Aplica ecualizacion o expansion primero.")
            else:
                sufijo = "ecualizada" if "ecual" in operacion_actual.lower() else "expandida"
                nueva_ruta = guardar_imagen(imagen_procesada, ruta_cargada, sufijo)
                print(f"\n  Imagen guardada: {nueva_ruta}")

        elif opcion == "0":
            print("\n  Saliendo del programa.")
            break

        else:
            print("\n  [!] Opcion no reconocida.")

        print()


def ejecutar_por_argumentos(args: argparse.Namespace) -> None:
    imagen = cargar_imagen(args.image)
    if imagen is None:
        raise SystemExit(1)

    if args.operation == "equalize":
        procesada = ecualizar_histograma(imagen)
        operacion = "Ecualizacion"
        sufijo = "ecualizada"
    else:
        procesada = expandir_histograma(imagen, args.min, args.max)
        operacion = f"Expansion ({args.min}-{args.max})"
        sufijo = "expandida"

    if args.save:
        print(f"  Imagen guardada: {guardar_imagen(procesada, args.image, sufijo)}")

    mostrar_resultados(imagen, procesada, operacion, args.figure)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Procesamiento de histogramas en imagenes de grises.")
    parser.add_argument("--image", help="Ruta de una imagen .jpg, .jpeg o .png en escala de grises.")
    parser.add_argument(
        "--operation",
        choices=("equalize", "expand"),
        default="equalize",
        help="Operacion a aplicar si se usa --image.",
    )
    parser.add_argument("--min", type=int, default=0, help="Nivel minimo para expansion.")
    parser.add_argument("--max", type=int, default=MAX_NIVEL, help="Nivel maximo para expansion.")
    parser.add_argument("--save", action="store_true", help="Guardar la imagen procesada.")
    parser.add_argument("--figure", help="Ruta opcional para guardar la figura comparativa.")
    return parser.parse_args()


if __name__ == "__main__":
    argumentos = parse_args()
    if argumentos.image:
        ejecutar_por_argumentos(argumentos)
    else:
        run()
