import pandas as pd
import requests


def send_mails(lista_dict_mails: list) -> None:
    """Envía el mail a través del servicio en la VM en reportería
        {"to_emails": str o list, 
        "subject": str,
        "filename": str,  
        "body": str o html file,
        "body_type": str o html}
    """

    if not lista_dict_mails:
        return print("No se encontraron mails")
    
    ip_vm = "172.27.20.8"
    url = f"http://{ip_vm}:8000/send-email"
    headers = {
        "Content-Type": "application/json"
    }
    try:
        mails_status_200 = 0
        for params in lista_dict_mails:
            payload = {        
                "to_emails": params['to_emails'],
                "subject": params['subject'],
                "filename": params['filename'],  
                "body": params['body'],
                "body_type": params['body_type']
            }
            response = requests.post(url, headers=headers, json=payload)
            print(response.status_code)
            print(response.text)
            if response.status_code != 200:
                print(f"Error al enviar mail a {params['to_emails']}: {response.text}")
            else:
                mails_status_200 += 1

        print(f'Se han enviado {mails_status_200} de {len(lista_dict_mails)} mails correctamente.')
        return
    
    except Exception as e:
        print(f'No se ha podido comenzar el envío de mails: {e}')
        return