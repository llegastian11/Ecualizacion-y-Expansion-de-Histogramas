# Histograma App para VS Code

Proyecto en Python para cargar imagenes en escala de grises, calcular histogramas de 8 niveles, ecualizar y expandir contraste.

## Instalacion

Desde la carpeta del proyecto:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

En Windows:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Ejecutar con interfaz grafica

```bash
python histograma_gui.py
```

La ventana permite cargar una imagen, ver la comparacion original/procesada, aplicar ecualizacion, expansion y guardar el resultado.

## Ejecutar con menu de terminal

```bash
python histograma_app.py
```

En la opcion de cargar imagen puedes escribir la ruta completa o arrastrar el archivo a la terminal de VS Code.

## Ejecutar directo por terminal

Ecualizar y guardar:

```bash
python histograma_app.py --image imagen.jpg --operation equalize --save
```

Expandir a niveles 0-7 y guardar:

```bash
python histograma_app.py --image imagen.jpg --operation expand --min 0 --max 7 --save
```

Guardar tambien la figura comparativa:

```bash
python histograma_app.py --image imagen.jpg --operation expand --save --figure resultado.png
```
