import psycopg2
import gspread
from google.oauth2.service_account import Credentials

def sincronizar_datos():
    # --- CONFIGURACIÓN ---
    # RECUERDA: Esta IP debe ser la PÚBLICA cuando lo subas a GitHub
    DB_CONFIG = {
        "dbname": "GRMDW",
        "user": "richard.guevara",
        "password": "G8#Rh25",
        "host": "10.0.22.78", # <--- Cambiar por IP Pública para GitHub
        "port": 5432
    }
    
    SHEET_NAME = "AsignaciónLetsmovil # El nombre exacto de tu archivo en Drive
    
    try:
        # 1. Conexión a Postgres
        print("Conectando a la base de datos...")
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()

        # 2. Extraer datos (Corregido el nombre de la tabla)
        print("Extrayendo datos...")
        cur.execute("SELECT * FROM public.\"DimEmpleados\"") # Ajustado por si tiene mayúsculas
        
        # Obtener encabezados y filas
        columnas = [desc[0] for desc in cur.description]
        filas = cur.fetchall()

        # 3. Conexión a Google Sheets
        print("Conectando a Google Sheets...")
        scope = ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
        # El archivo credentials.json lo debes generar en Google Cloud Console
        creds = Credentials.from_service_account_file("credentials.json", scopes=scope)
        client = gspread.authorize(creds)
        
        # Abrir la hoja
        sheet = client.open(SHEET_NAME).sheet1

        # 4. Limpiar y escribir nuevos datos
        print("Actualizando Google Sheet...")
        sheet.clear()
        
        # Convertir todo a string para evitar errores de formato JSON en la API
        datos_finales = [columnas] + [[str(celda) if celda is not None else "" for celda in fila] for fila in filas]
        
        sheet.update('A1', datos_finales)
        print("¡Sincronización exitosa!")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'conn' in locals():
            cur.close()
            conn.close()

if __name__ == "__main__":
    sincronizar_datos()
