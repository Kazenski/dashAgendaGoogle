from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import pandas as pd
import time


def extrair_eventos_tela():
    chrome_options = Options()
    chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")

    print("Conectando ao Chrome na porta 9222...")
    try:
        driver = webdriver.Chrome(options=chrome_options)
    except Exception:
        print("Erro: Não foi possível conectar ao Chrome. Certifique-se de que está aberto em modo de depuração.")
        return

    # ==========================================
    # 1. USAR A ABA ATIVA
    # ==========================================
    print("\nUtilizando a aba que está ativa na sua tela...")
    url_atual = driver.current_url

    # Validação rápida de segurança
    if "calendar.google.com" not in url_atual.lower():
        print(
            f"⚠️ AVISO: A aba ativa não parece ser o Google Calendar (URL atual: {url_atual}).")
        print("Por favor, deixe a aba da Agenda na frente antes de dar o Play.")
        return

    print(" -> Aba da Agenda confirmada! Lendo a grade de eventos...")
    time.sleep(2)  # Pausa rápida para o DOM respirar

    # ==========================================
    # 2. EXTRAIR OS EVENTOS DA TELA
    # ==========================================
    # O Google usa o atributo 'data-eventid' nas caixinhas dos eventos
    elementos_evento = driver.find_elements(By.XPATH, "//div[@data-eventid]")

    lista_eventos = []

    for el in elementos_evento:
        # Texto da caixa colorida
        texto_visivel = el.text.strip()

        # Detalhes completos lidos pelos sistemas de acessibilidade (tem o horário exato)
        detalhes_ocultos = el.get_attribute("aria-label")

        if texto_visivel or detalhes_ocultos:
            lista_eventos.append({
                "Texto_Visivel": texto_visivel.replace('\n', ' | '),
                "Detalhes_Completos": detalhes_ocultos if detalhes_ocultos else "Sem detalhes"
            })

    # ==========================================
    # 3. SALVAR OS DADOS
    # ==========================================
    if lista_eventos:
        df = pd.DataFrame(lista_eventos)
        print(f"\n✅ SUCESSO: Foram extraídos {len(df)} eventos desta tela!")
        print("-" * 50)
        print(df.head())  # Mostra os primeiros
        print("-" * 50)

        df.to_csv("meus_eventos.csv", index=False, encoding='utf-8-sig')
        print("\nArquivo 'meus_eventos.csv' gerado com sucesso na pasta do projeto.")
    else:
        print("\n❌ Nenhum evento encontrado nesta tela.")


if __name__ == "__main__":
    extrair_eventos_tela()
