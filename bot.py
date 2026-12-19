import os
import sys
import re
import requests
from playwright.sync_api import sync_playwright
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import ImageClip

# 1. Detectar si toca Stock Normal o Mirage Island
tipo_stock = sys.argv[1] if len(sys.argv) > 1 else "normal"
archivo_fondo = "1fondo.png" if tipo_stock == "normal" else "2fondo.png"
titulo_stock = "STOCK NORMAL" if tipo_stock == "normal" else "MIRAGE ISLAND STOCK"

# Catálogo oficial de precios (Beli, Robux) para validar datos reales
CATALOGO_FRUTAS = {
    "rocket": ("5,000", "50"), "spin": ("7,500", "75"), "blade": ("30,000", "100"),
    "spring": ("60,000", "180"), "bomb": ("80,000", "220"), "smoke": ("100,000", "250"),
    "spike": ("180,000", "380"), "flame": ("250,000", "550"), "ice": ("350,000", "750"),
    "sand": ("420,000", "850"), "dark": ("500,000", "950"), "eagle": ("550,000", "975"),
    "diamond": ("600,000", "1,000"), "light": ("650,000", "1,100"), "rubber": ("750,000", "1,200"),
    "ghost": ("940,000", "1,275"), "magma": ("960,000", "1,300"), "quake": ("1,000,000", "1,500"),
    "buddha": ("1,200,000", "1,650"), "love": ("1,300,000", "1,700"), "creation": ("1,400,000", "1,750"),
    "spider": ("1,500,000", "1,800"), "sound": ("1,700,000", "1,900"), "phoenix": ("1,800,000", "2,000"),
    "portal": ("1,900,000", "2,000"), "lightning": ("2,100,000", "2,100"), "pain": ("2,300,000", "2,200"),
    "blizzard": ("2,400,000", "2,250"), "gravity": ("2,500,000", "2,300"), "mammoth": ("2,700,000", "2,350"),
    "t-rex": ("2,700,000", "2,350"), "dough": ("2,800,000", "2,400"), "shadow": ("2,900,000", "2,425"),
    "venom": ("3,000,000", "2,450"), "gas": ("3,200,000", "2,500"), "spirit": ("3,400,000", "2,550"),
    "tiger": ("5,000,000", "3,000"), "yeti": ("5,000,000", "3,000"), "magnet": ("5,500,000", "3,200"),
    "kitsune": ("8,000,000", "4,000"), "control": ("9,000,000", "4,000"), "dragon": ("15,000,000", "5,000")
}

# 2. Leer stock en vivo directamente desde FruityBlox
# 2. Leer stock en vivo directamente desde BloxInformer
# 2. Leer stock en vivo con navegador real desde Gamersberg
def obtener_stock():
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto("https://www.gamersberg.com/blox-fruits/stock", timeout=45000)
            page.wait_for_timeout(5000)  # Esperar 5s a que cargue el stock en vivo
            texto_completo = page.inner_text("body")
            browser.close()

        # Recortar exactamente la sección Normal Stock o Mirage Stock
        if "Normal Stock" in texto_completo and "Mirage Stock" in texto_completo:
            parte_normal = texto_completo.split("Normal Stock")[-1].split("Mirage Stock")[0]
            parte_mirage = texto_completo.split("Mirage Stock")[-1].split("Live stock by")[0]
            bloque = parte_normal if tipo_stock == "normal" else parte_mirage
        else:
            return []

        encontradas = []
        for fruta in CATALOGO_FRUTAS.keys():
            patron = r'\b' + re.escape(fruta.replace("-", "[- ]?")) + r'\b'
            if re.search(patron, bloque, re.IGNORECASE):
                beli, robux = CATALOGO_FRUTAS[fruta]
                encontradas.append({"name": fruta, "beli": beli, "robux": robux})
        return encontradas
    except Exception as e:
        print("Error leyendo web con navegador:", e)
    return []


            encontradas = []
            for fruta in CATALOGO_FRUTAS.keys():
                patron = r'\b' + re.escape(fruta.replace("-", "[- ]?")) + r'\b'
                if re.search(patron, bloque, re.IGNORECASE):
                    beli, robux = CATALOGO_FRUTAS[fruta]
                    encontradas.append({"name": fruta, "beli": beli, "robux": robux})
            return encontradas
    except Exception as e:
        print("Error leyendo web de stock:", e)
    return []


frutas = obtener_stock()

if not frutas:
    print("No se obtuvieron datos válidos del stock. Cancelando para evitar errores.")
    sys.exit(0)

print(f"Stock detectado ({tipo_stock}): {[f['name'] for f in frutas]}")

# 3. Cargar fondo 1080x1920 y preparar el lienzo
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

ahora = datetime.now().strftime("%d/%m/%Y - %H:%M")
texto_con_borde(draw, (120, 140), titulo_stock, font_titulo, "#FFD700")
texto_con_borde(draw, (120, 230), f"Actualizado: {ahora}", font_fecha, "#FFFFFF")

# 4. Pegar cada fruta (ajustando espacio si salen muchas en Mirage)
espacio_y = 185 if len(frutas) > 6 else 210
y_actual = 340

for item in frutas:
    nombre_fruta = item["name"]
    precio_beli = item["beli"]
    precio_robux = item["robux"]

    nombre_archivo = f"{nombre_fruta}.png"
    ruta_icono = nombre_archivo if os.path.exists(nombre_archivo) else "default.png"

    if os.path.exists(ruta_icono):
        icono = Image.open(ruta_icono).convert("RGBA").resize((150, 150))
        img.paste(icono, (110, y_actual), icono)

    texto_con_borde(draw, (290, y_actual + 15), nombre_fruta.upper(), font_fruta, "#FFFFFF")
    texto_precios = f"${precio_beli} Beli  |  {precio_robux} R$"
    texto_con_borde(draw, (290, y_actual + 80), texto_precios, font_precio, "#7CFC00")

    y_actual += espacio_y

# Guardar imagen y convertirla a video MP4 de 4 segundos
img.convert("RGB").save("resultado.png")
clip = ImageClip("resultado.png").set_duration(4)
clip.write_videofile("video_stock.mp4", fps=24, codec="libx264", audio=False)

# 5. Enviar el video listo al Webhook de Make
webhook_url = os.environ.get("MAKE_WEBHOOK_URL")
if webhook_url:
    with open("video_stock.mp4", "rb") as video_file:
        res = requests.post(webhook_url, files={"video": video_file}, data={"tipo": tipo_stock})
        print("Enviado a Make. Respuesta:", res.status_code)
