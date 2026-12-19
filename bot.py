import os
import sys
import json
import requests
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import ImageClip

#1. Detectar si toca Stock Normal o Mirage Island
tipo_stock = sys.argv[1] if len(sys.argv) > 1 else "normal"
archivo_fondo = "1fondo.png" if tipo_stock == "normal" else "2fondo.png"
titulo_stock = "STOCK NORMAL" if tipo_stock == "normal" else "MIRAGE ISLAND STOCK"

#2. Consultar datos reales desde la API publica
def obtener_stock():
  url = "https://blox-fruits-api.onrender.com/api/bloxfruits/stock"
  try:
    respuesta = requests.get(url, timeout=45)
    if respuesta.status_code == 200:
      datos = respuesta.json()
      resultado = datos.get("result", datos)
      if isinstance(resultado, str):
        resultado = json.loads(resultado)
      return resultado.get("normal", []) if tipo_stock == "normal" else resultado.get("mirage", [])
  except Exception as e:
    print("Error consultando API:", e)
  return []

frutas = obtener_stock()

#Si la fuente falla o viene vacia, se detiene sin gastar creditos de Make
if not frutas:
  print("No se obtuvieron datos validos del stock. Camcelando para evitar errores.")
  sys.exit(0)

#3. Cargar fondo 1080x1920 y preparar el lienzo
img = Image.open(archivo_fondo).convert("RGBA").resize((1080, 1920))
draw = ImageDraw.Draw(img)

try:
  font_titulo = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 65)
  font_fruta = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48)
  font_precio = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 38)
  font_fecha = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 35)
except:
  font_titulo = font_fruta = font_precio = font_fecha = ImageFont.load_default()
def texto_con_borde(draw, pos, texto, font, color_relleno="white", color_borde="black"):
  x, y = pos
  for dx in [-3, 0, 3]:
    for dy in [-3, 0, 3]:
      draw.text((x + dx, y + dy), texto, font=font, fill=color_borde)
  draw.text((x, y), texto, font=font, fill=color_relleno)

#Encabezado y hora de actualizacion
ahora = datetime.now().strftime("%d/%m/%Y - %H:%M")
texto_con_borde(draw, (120, 140), titulo_stock, font_titulo, "#FFD700")
texto_con_borde(draw, (120, 230), f"Actualizado: {ahora}", font_fecha, "#FFFFFF")

#4. Pegar cada fruta, nombre y precios en Beli / Robux
y_actual = 360
for item in frutas:
  nombre_fruta = item.get("name", "Desconocida")
  precio_beli = item.get("beli", item.get("price", "N/A"))
  precio_robux = item.get("robux", "")

  #Buscar Archivo en minusculas (ej. kitsune.png)
  nombre_archivo = f"{nombre_fruta.lower().replace(' ', '-')}.png"
  ruta_icono = nombre_archivo if os.path.exists(nombre_archivo) else "default.png"

  if os.path.exists(ruta_icono):
    icono = Image.open(ruta_icono).convert("RGBA").resize((160, 160))
    img.paste(icono, (110, y_actual), icono)

    texto_con_borde(draw, (300, y_actual + 15), nombre_fruta.upper(), font_fruta, "#FFFFFF")
    texto_precios = f"${precio_beli} Beli" + (f" | {precio_robux} R$" if precio_robux else "")
    texto_con_borde(draw, (300, y_actual + 80), texto_precios, font_precio, "#7CFC00")

    y_actual += 200


#Guardar imagen y convertirla en video MP4 de 4 segundos para Tiktok
img.convert("RGB").save("resultado.png")
clip = ImageClip("resultado.png").set_duration(4)
clip.write_videofile("video_stock.mp4", fps=24, codec="libx264", audio=False)

#5. Enviar el video terminado al Webhook de Make
webhook_url = os.environ.get("MAKE_WEBHOOK_URL")
if webhook_url:
  with open("video_stock.mp4", "rb") as video_file:
    res = requests.post(webhook_url, files={"video": video_file}, data={"tipo": tipo_stock})
    print("Enviado a Make. Respuesta:", res.status_code)
