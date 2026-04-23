import datetime
import os.path
import pandas as pd
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Se alterar estes âmbitos, elimine o ficheiro token.json.
SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']


def obter_eventos():
    creds = None
    # O ficheiro token.json armazena os tokens de acesso do utilizador.
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)

    # Se não houver credenciais válidas, peça ao utilizador para fazer login.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    service = build('calendar', 'v3', credentials=creds)

    # Buscar os eventos dos últimos 30 dias
    agora = datetime.datetime.utcnow()
    inicio = (agora - datetime.timedelta(days=30)).isoformat() + 'Z'

    print('A extrair eventos...')
    events_result = service.events().list(calendarId='primary', timeMin=inicio,
                                          singleEvents=True, orderBy='startTime').execute()
    events = events_result.get('items', [])

    if not events:
        print('Nenhum evento encontrado.')
        return

    lista_eventos = []
    for event in events:
        inicio_evento = event['start'].get(
            'dateTime', event['start'].get('date'))
        fim_evento = event['end'].get('dateTime', event['end'].get('date'))

        # Calcular duração (se não for evento de dia inteiro)
        if 'T' in inicio_evento:
            fmt = "%Y-%m-%dT%H:%M:%S%z"
            # Limpeza rápida para fusos horários (removendo o ':' do final se necessário)
            d1 = datetime.datetime.strptime(
                inicio_evento[:-3] + inicio_evento[-2:], fmt)
            d2 = datetime.datetime.strptime(
                fim_evento[:-3] + fim_evento[-2:], fmt)
            duracao = (d2 - d1).total_seconds() / 3600  # horas
        else:
            duracao = 8  # Padrão para dia inteiro (ex: feriados)

        lista_eventos.append({
            'Resumo': event.get('summary', 'Sem Título'),
            'Início': inicio_evento,
            'Duração_Horas': duracao,
            'Cor': event.get('colorId', 'Padrão')
        })

    df = pd.DataFrame(lista_eventos)
    return df


if __name__ == "__main__":
    dados = obter_eventos()
    print(dados.head())
    # Aqui iremos guardar para o Dashboard
    dados.to_csv('meus_eventos.csv', index=False)
