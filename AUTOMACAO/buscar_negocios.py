import os
import time
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GOOGLE_PLACES_API_KEY")

if not API_KEY:
    raise ValueError("Chave GOOGLE_PLACES_API_KEY não encontrada no arquivo .env")

CIDADES = [
    "Itapecerica da Serra SP",
    "Embu-Guaçu SP"
]

TERMOS = [
    "escritório contábil",
    "contabilidade",
    "imobiliária",
    "clínica médica",
    "clínica odontológica",
    "autoescola",
    "despachante",
    "assistência técnica",
    "loja de peças",
    "distribuidora",
    "atacadista",
    "transportadora",
    "logística",
    "escola profissionalizante",
    "curso profissionalizante",
    "empresa de eventos",
    "gráfica",
    "loja de material de construção",
    "pet shop",
    "oficina mecânica"
]

URL = "https://places.googleapis.com/v1/places:searchText"

headers = {
    "Content-Type": "application/json",
    "X-Goog-Api-Key": API_KEY,
    "X-Goog-FieldMask": (
        "places.id,"
        "places.displayName,"
        "places.formattedAddress,"
        "places.nationalPhoneNumber,"
        "places.internationalPhoneNumber,"
        "places.websiteUri,"
        "places.googleMapsUri,"
        "places.rating,"
        "places.userRatingCount,"
        "places.businessStatus"
    )
}

resultados = []

for cidade in CIDADES:
    for termo in TERMOS:
        query = f"{termo} em {cidade}"

        print(f"Pesquisando: {query}")

        body = {
            "textQuery": query,
            "languageCode": "pt-BR",
            "regionCode": "BR",
            "maxResultCount": 10
        }

        try:
            response = requests.post(
                URL,
                headers=headers,
                json=body,
                timeout=30
            )

            if response.status_code != 200:
                print("Erro na requisição:")
                print(response.text)
                continue

            dados = response.json()

            for place in dados.get("places", []):
                resultados.append({
                    "cidade_pesquisada": cidade,
                    "nicho_pesquisado": termo,
                    "empresa": place.get("displayName", {}).get("text"),
                    "telefone": place.get("nationalPhoneNumber"),
                    "telefone_internacional": place.get("internationalPhoneNumber"),
                    "site": place.get("websiteUri"),
                    "endereco": place.get("formattedAddress"),
                    "avaliacao": place.get("rating"),
                    "qtd_avaliacoes": place.get("userRatingCount"),
                    "status": place.get("businessStatus"),
                    "google_maps": place.get("googleMapsUri"),
                    "place_id": place.get("id")
                })

            time.sleep(1)

        except requests.exceptions.RequestException as erro:
            print(f"Erro ao buscar {query}: {erro}")

df = pd.DataFrame(resultados)

if not df.empty:
    df = df.drop_duplicates(subset=["place_id"])

    df["prioridade"] = ""
    df["possivel_dor"] = ""
    df["possivel_servico"] = ""
    df["status_contato"] = ""
    df["observacao"] = ""

    df.to_csv(
        "negocios_potenciais_equilibrio_tech.csv",
        index=False,
        encoding="utf-8-sig"
    )

    df.to_excel(
        "negocios_potenciais_equilibrio_tech.xlsx",
        index=False
    )

    print("\nArquivos gerados com sucesso!")
    print(f"Total de empresas encontradas: {len(df)}")
    print(df.head())
else:
    print("\nNenhuma empresa encontrada.")