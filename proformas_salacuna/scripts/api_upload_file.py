from fastapi import FastAPI, File, Form, UploadFile, Header, Path
from fastapi.responses import StreamingResponse
from fastapi.responses import JSONResponse
from starlette.middleware.cors import CORSMiddleware
from pathlib import Path
from dotenv import load_dotenv
import datetime
import json
import os



load_dotenv()
LOG_FILE = Path(os.getenv("LOG_FILE"))


def registrar_consumo_api(endpoint: str,
status_code: int, response_body: dict,
params:dict) -> bool:
    
    try:
        registro = {
            "timestamp": datetime.datetime.now().isoformat(),
            "endpoint": endpoint,
            "status_code": status_code,
            "response": response_body,
            "params": params
        }
        
        if os.path.exists(LOG_FILE):

            try:
                with open(LOG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except json.JSONDecodeError:
                data = []
        
        else: data = []

        data.append(registro)
        
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
            return True

    except Exception as e:
        print(f"Error registrando consumo API: {e}")
        return False
    


api = FastAPI() 

""""
agregamos middleweare (componente que se ejecuta antes de que una solicitud llegue
llegue a un endpoint)
"""

api.add_middleware( 
    CORSMiddleware,
    allow_origins = ["*"], 
    allow_credentials = True,
    allow_methods = ["*"],
    allow_headers = ["*"],
)

"""
Ahora creamos endpoint HTTP con path "/subir-archivos-transbank"
Responde a solicitudes del tipo POST  
Registra la función subir_archivo_transbank como endpoint
"""
@api.post("/llenar")
async def subir_archivo_transbank(
        archivo: UploadFile = File(..., description="texto"),
    ):
    params = {
        "archivo": archivo.filename,
    }
    try:
    

        output = 'completar'

        response_body = {
            "mensaje": f"Archivos: '{archivo.filename}' se ha subido correctamente",
        }
        
        registro = registrar_consumo_api("/subir-archivos-transbank", 200, response_body, params)
        if registro == True:
            return StreamingResponse(
                output,
                media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                headers={"Content-Disposition": "attachment; filename=resultados.xlsx"})
        else:
            return JSONResponse(status_code=500, content={"detail": "Error al registrar el consumo de la API"})

    except Exception as e:
        response_body = {
            "detail": f"Error inesperado: {str(e)}"
        }
        registro = registrar_consumo_api("/subir-archivo-transbank", 500, response_body, params)
        return JSONResponse(status_code=500, content=response_body)