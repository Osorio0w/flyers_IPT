import pandas as pd
from PIL import Image, ImageDraw, ImageFont
import os
from datetime import datetime

class GeneradorFlyers:
    def __init__(self, archivo_excel):
        """
        Inicializa el generador de flyers
        :param archivo_excel: Ruta del archivo Excel con los productos
        """
        self.archivo_excel = archivo_excel
        self.datos_productos = None
        self.ruta_salida = "flyers_generados"
        
        # Crear carpeta de salida si no existe
        if not os.path.exists(self.ruta_salida):
            os.makedirs(self.ruta_salida)
    
    def cargar_datos(self):
        """Carga los datos desde el archivo Excel"""
        try:
            # Leer el archivo Excel
            self.datos_productos = pd.read_excel(self.archivo_excel)
            print(f"✓ Se cargaron {len(self.datos_productos)} productos")
            return True
        except Exception as e:
            print(f"✗ Error al cargar el archivo Excel: {e}")
            return False
    
    def generar_flyer(self, producto, indice):
        """
        Genera un flyer para un producto
        :param producto: Diccionario con datos del producto
        :param indice: Número de índice para el nombre del archivo
        """
        # Dimensiones del flyer (puedes ajustar según necesites)
        ancho = 800
        alto = 1000
        
        # Crear imagen con fondo blanco
        imagen = Image.new('RGB', (ancho, alto), 'white')
        dibujo = ImageDraw.Draw(imagen)
        
        try:
            # Intentar cargar fuentes (usa una por defecto si no encuentra)
            try:
                titulo_font = ImageFont.truetype("arial.ttf", 36)
                precio_font = ImageFont.truetype("arial.ttf", 48)
                desc_font = ImageFont.truetype("arial.ttf", 24)
                normal_font = ImageFont.truetype("arial.ttf", 20)
            except:
                # Fuentes por defecto si no se encuentran las especificadas
                titulo_font = ImageFont.load_default()
                precio_font = ImageFont.load_default()
                desc_font = ImageFont.load_default()
                normal_font = ImageFont.load_default()
            
            # Título del producto
            titulo = str(producto.get('nombre', 'Producto sin nombre'))
            dibujo.text((ancho//2, 50), titulo, fill='black', font=titulo_font, anchor='mm')
            
            # Imagen del producto (si existe la columna 'imagen_url' o 'imagen_path')
            try:
                if 'imagen' in producto:
                    ruta_imagen = str(producto['imagen'])
                    if os.path.exists(ruta_imagen):
                        img_producto = Image.open(ruta_imagen)
                        # Redimensionar manteniendo proporción
                        img_producto.thumbnail((600, 400))
                        # Centrar la imagen
                        x = (ancho - img_producto.width) // 2
                        y = 120
                        imagen.paste(img_producto, (x, y))
                        y_offset = y + img_producto.height + 30
                    else:
                        y_offset = 150
                        dibujo.text((ancho//2, 150), "Sin imagen", fill='gray', font=normal_font, anchor='mm')
                else:
                    y_offset = 150
            except:
                y_offset = 150
                dibujo.text((ancho//2, 150), "Imagen no disponible", fill='gray', font=normal_font, anchor='mm')
            
            # Precio
            if 'precio' in producto:
                precio = f"${float(producto['precio']):.2f}"
                dibujo.text((ancho//2, y_offset), precio, fill='green', font=precio_font, anchor='mm')
                y_offset += 80
            
            # Descripción
            if 'descripcion' in producto:
                descripcion = str(producto['descripcion'])
                # Dividir descripción en líneas si es muy larga
                max_caracteres = 50
                if len(descripcion) > max_caracteres:
                    palabras = descripcion.split()
                    lineas = []
                    linea_actual = ""
                    for palabra in palabras:
                        if len(linea_actual + " " + palabra) <= max_caracteres:
                            linea_actual += " " + palabra
                        else:
                            lineas.append(linea_actual.strip())
                            linea_actual = palabra
                    lineas.append(linea_actual.strip())
                    
                    for i, linea in enumerate(lineas[:3]):  # Máximo 3 líneas
                        dibujo.text((ancho//2, y_offset), linea, fill='black', font=desc_font, anchor='mm')
                        y_offset += 40
                else:
                    dibujo.text((ancho//2, y_offset), descripcion, fill='black', font=desc_font, anchor='mm')
                    y_offset += 40
            
            # Características adicionales
            y_offset += 20
            caracteristicas = []
            
            for columna, valor in producto.items():
                if columna not in ['nombre', 'precio', 'descripcion', 'imagen'] and not pd.isna(valor):
                    caracteristicas.append(f"{columna}: {valor}")
            
            for i, caracteristica in enumerate(caracteristicas[:4]):  # Máximo 4 características
                dibujo.text((50, y_offset), caracteristica, fill='darkblue', font=normal_font)
                y_offset += 30
            
            # Pie de página
            dibujo.text((ancho//2, alto - 30), f"ID: {indice:03d}", fill='gray', font=normal_font, anchor='mm')
            
            # Guardar imagen
            nombre_archivo = f"flyer_{indice:03d}_{titulo[:20].replace(' ', '_')}.png"
            ruta_completa = os.path.join(self.ruta_salida, nombre_archivo)
            imagen.save(ruta_completa)
            
            print(f"✓ Flyer generado: {nombre_archivo}")
            return ruta_completa
            
        except Exception as e:
            print(f"✗ Error al generar flyer para producto {indice}: {e}")
            return None
    
    def generar_todos(self):
        """Genera flyers para todos los productos"""
        if self.datos_productos is None:
            print("✗ No hay datos cargados. Ejecuta cargar_datos() primero.")
            return []
        
        flyers_generados = []
        print(f"\nGenerando {len(self.datos_productos)} flyers...")
        
        for i, (_, fila) in enumerate(self.datos_productos.iterrows(), 1):
            producto = fila.to_dict()
            ruta_flyer = self.generar_flyer(producto, i)
            if ruta_flyer:
                flyers_generados.append(ruta_flyer)
        
        print(f"\n✅ Se generaron {len(flyers_generados)} flyers en la carpeta '{self.ruta_salida}/'")
        return flyers_generados

# Función principal para ejecutar desde línea de comandos
def main():
    import sys
    
    # Verificar argumentos
    if len(sys.argv) > 1:
        archivo_excel = sys.argv[1]
    else:
        # Buscar archivos Excel en el directorio actual
        archivos_excel = [f for f in os.listdir('.') if f.endswith(('.xlsx', '.xls'))]
        
        if archivos_excel:
            print("Archivos Excel encontrados:")
            for i, archivo in enumerate(archivos_excel, 1):
                print(f"  {i}. {archivo}")
            
            if len(archivos_excel) == 1:
                archivo_excel = archivos_excel[0]
                print(f"\nUsando: {archivo_excel}")
            else:
                seleccion = input("\nIngresa el número del archivo a usar: ")
                try:
                    archivo_excel = archivos_excel[int(seleccion)-1]
                except:
                    print("Selección inválida. Usando el primero.")
                    archivo_excel = archivos_excel[0]
        else:
            print("No se encontraron archivos Excel.")
            print("Crea un archivo Excel con los datos de tus productos.")
            print("Columnas sugeridas: nombre, precio, descripcion, imagen (opcional)")
            return
    
    # Crear generador y procesar
    generador = GeneradorFlyers(archivo_excel)
    
    if generador.cargar_datos():
        generador.generar_todos()

if __name__ == "__main__":
    main()