import pandas as pd
import re
from datetime import datetime


def processar_dados():
    try:
        # Carrega os dados extraídos pelo robô
        df = pd.DataFrame(pd.read_csv('meus_eventos.csv'))

        eventos_processados = []

        for index, row in df.iterrows():
            detalhes = row['Detalhes_Completos']

            # Regex para extrair data e horas (Ex: "23 de abr. de 2026 das 09:00 às 10:00")
            # Este padrão pode variar levemente dependendo do idioma do seu Chrome
            padrao_hora = re.findall(r'(\d{2}:\d{2})', detalhes)

            if len(padrao_hora) >= 2:
                hora_inicio = padrao_hora[0]
                hora_fim = padrao_hora[1]

                # Cálculo simples de duração
                h1, m1 = map(int, hora_inicio.split(':'))
                h2, m2 = map(int, hora_fim.split(':'))
                duracao_minutos = (h2 * 60 + m2) - (h1 * 60 + m1)
                duracao_horas = round(duracao_minutos / 60, 2)

                # Identificar Categoria (Baseado no título ou nas suas aulas habituais)
                titulo = row['Texto_Visivel'].upper()
                if "DAILY" in titulo or "PLANNING" in titulo:
                    categoria = "Gestão/TI"
                elif "AULA" in titulo or "DS" in titulo:
                    categoria = "Educação/Aulas"
                elif "IMPERIALL" in titulo:
                    categoria = "Projeto Imperiall"
                else:
                    categoria = "Outros"

                eventos_processados.append({
                    "Data": detalhes.split(',')[1].strip() if ',' in detalhes else "N/A",
                    "Evento": row['Texto_Visivel'],
                    "Categoria": categoria,
                    "Horas": duracao_horas
                })

        df_final = pd.DataFrame(eventos_processados)

        # Gerar o CSV resumido para o Google Sheets
        df_final.to_csv('dados_dashboard.csv',
                        index=False, encoding='utf-8-sig')

        print("\n✅ Dados processados!")
        print(f"Total de horas analisadas: {df_final['Horas'].sum()}h")
        print(df_final.groupby('Categoria')['Horas'].sum())

    except Exception as e:
        print(f"Erro ao processar: {e}")


if __name__ == "__main__":
    processar_dados()
