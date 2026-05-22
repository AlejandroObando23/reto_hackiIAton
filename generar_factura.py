from PIL import Image, ImageDraw, ImageFont
import os

def crear_factura():
    # Crear imagen blanca
    ancho, alto = 600, 800
    img = Image.new('RGB', (ancho, alto), color='white')
    draw = ImageDraw.Draw(img)
    
    # Texto de la factura
    texto_factura = """
    ======================================
           TALLER MECÁNICO "EL RÁPIDO"
    ======================================
    Factura No: 001-9923
    Fecha: 22-05-2026
    Cliente: Aseguradora XYZ
    Siniestro Ref: SIN-2026-05-998
    Vehículo: Toyota Corolla ABC-1234
    
    DETALLE DE REPUESTOS Y HONORARIOS:
    --------------------------------------
    CANT  DESCRIPCIÓN                    TOTAL
    --------------------------------------
    1     Faro delantero derecho        $150.00  * (Sobreprecio)
    1     Parachoques delantero         $250.00
    1     Faro trasero derecho          $ 90.00  * (No corresponde a choque frontal)
    1     M.O. Enderezada frontal       $150.00
    1     M.O. Pintura frontal          $100.00
    1     M.O. Pintura frontal          $100.00  * (Duplicado)
    --------------------------------------
    SUBTOTAL:                           $840.00
    IVA (15%):                          $126.00
    TOTAL A PAGAR:                      $966.00
    ======================================
    """
    
    # Intentar cargar una fuente monoespaciada si es posible
    try:
        # En Windows suele estar cour.ttf (Courier New)
        font = ImageFont.truetype("cour.ttf", 16)
    except IOError:
        # Fallback a fuente por defecto
        font = ImageFont.load_default()

    # Dibujar el texto en la imagen
    draw.text((30, 30), texto_factura, fill="black", font=font)
    
    # Guardar en la carpeta data
    os.makedirs("data", exist_ok=True)
    ruta_guardado = os.path.join("data", "factura_ejemplo.png")
    img.save(ruta_guardado)
    print(f"Factura guardada en {ruta_guardado}")

if __name__ == "__main__":
    crear_factura()
