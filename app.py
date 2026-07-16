#=============================================================
#   PORTAL ANALITICO DE SEGUROS                              #
#   APIs | JSON | PANDAS | GRAFICOS                          #
#   Rodar gerar_dados.py antes                               #
#    Endereço: http://localhost5000                          #
#=============================================================

import os
import json
import time

import requests 
import pandas as pd
from flask import Flask, jsonify

import matplotlib
matplotlib.use("Agg") #Backend sem janela (necessário para nosso flask)
import matplotlib.pyplot as plt

from gerar_dados import  gerar

app = Flask(__name__)
app.json.ensure_ascii = False # acentos corretos no JSON 

#cria as pastas necessarias para nosso sistema de arquivos
os.makedirs("static", exist_ok= True)
os.makedirs("exportacoes", exist_ok=True)

#se o csv não existir (culpa do usuário que não leu!!!
#vamos ajudar ele e gerar o csv

if not os.path.exists("clientes.csv"):
    gerar()

df = pd.read_csv("clientes.csv")

colunas_numericas = ["idade","veiculo","sinistros","tempo_habilitacao","premio"]

#=============================================================
#   FUNCOES DE APOIO DO NOSSO HTML                           #
#=============================================================

""" Envelopa qualquer conteudo em pagina HTML com bootstrap"""
def pagina(titulo, conteudo):
    return f"""
        <!DOCTYPE html>
    <html lang="pt-br">
    <head>
        <meta charset="utf-8">
        <title>{titulo}</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body class="bg-light">
        <nav class="navbar navbar-dark bg-dark mb-4">
            <div class="container">
                <a class="navbar-brand" href="/">🛡️ Portal Analítico de Seguros</a>
            </div>
        </nav>
        <div class="container pb-5">
            <h2 class="mb-4">{titulo}</h2>
            {conteudo}
            <p class="mt-4"><a href="/" class="btn btn-outline-dark">← Voltar ao Dashboard</a></p>
        </div>
    </body>
    </html>
    """

def pagina_grafico(titulo, arquivo, descricao):
    """Pagina padrao para exibir um grafico previamente salvo na pasta static"""
    v = int(time.time()) # evita o chache do navegador 
    return pagina(titulo, f"""
        <p class="text-muted">{descricao}</p>
        <img src="/static/{arquivo}?v={v}" class="img-fluid border rounded shadow-sm">
    """)

#=============================================================
#   DASHBOARD HOME
#=============================================================

@app.route("/")
def home():
    cards = f"""
        <div class="row g-3 mb-4">
        <div class="col-md-3">
            <div class="card text-center shadow-sm">
                <div class="card-body">
                    <h6 class="text-muted">Clientes</h6>
                    <h3>{len(df)}</h3>
                </div>
            </div>
        </div>
        <div class="col-md-3">
            <div class="card text-center shadow-sm">
                <div class="card-body">
                    <h6 class="text-muted">Prêmio Médio</h6>
                    <h3>R$ {df["premio"].mean():,.2f}</h3>
                </div>
            </div>
        </div>
        <div class="col-md-3">
            <div class="card text-center shadow-sm">
                <div class="card-body">
                    <h6 class="text-muted">Prêmio Máximo</h6>
                    <h3>R$ {df["premio"].max():,.2f}</h3>
                </div>
            </div>
        </div>
        <div class="col-md-3">
            <div class="card text-center shadow-sm">
                <div class="card-body">
                    <h6 class="text-muted">Sinistros Totais</h6>
                    <h3>{int(df["sinistros"].sum())}</h3>
                </div>
            </div>
        </div>
    </div>
    """
    menu = """
    <div class="row g-4">
        <div class="col-md-4">
            <h5>📋 Dados</h5>
            <div class="list-group">
                <a class="list-group-item" href="/clientes">/clientes — todos em JSON</a>
                <a class="list-group-item" href="/cliente/Cliente_15">/cliente/&lt;nome&gt; — busca individual</a>
                <a class="list-group-item" href="/tabela">/tabela — tabela HTML</a>
            </div>
        </div>
        <div class="col-md-4">
            <h5>📊 Análises</h5>
            <div class="list-group">
                <a class="list-group-item" href="/estatisticas">/estatisticas — resumo geral</a>
                <a class="list-group-item" href="/ranking">/ranking — top 20 prêmios</a>
                <a class="list-group-item" href="/alto-risco">/alto-risco — 3+ sinistros</a>
                <a class="list-group-item" href="/premium">/premium — prêmio &gt; 7000</a>
                <a class="list-group-item" href="/faixas">/faixas — por faixa etária</a>
            </div>
        </div>
        <div class="col-md-4">
            <h5>📈 Gráficos</h5>
            <div class="list-group">
                <a class="list-group-item" href="/grafico-histograma">Histograma de prêmios</a>
                <a class="list-group-item" href="/grafico-scatter">Scatter: veículo × prêmio</a>
                <a class="list-group-item" href="/grafico-boxplot">Boxplot: prêmio × sinistros</a>
                <a class="list-group-item" href="/grafico-sinistros">Distribuição de sinistros</a>
                <a class="list-group-item" href="/grafico-correlacao">Matriz de correlação</a>
            </div>
        </div>
        <div class="col-md-4">
            <h5>🌐 APIs Externas</h5>
            <div class="list-group">
                <a class="list-group-item" href="/cep/01001000">/cep/&lt;cep&gt; — ViaCEP</a>
                <a class="list-group-item" href="/ibge/maria">/ibge/&lt;nome&gt; — Censo IBGE</a>
            </div>
        </div>
        <div class="col-md-4">
            <h5>💾 Exportação</h5>
            <div class="list-group">
                <a class="list-group-item" href="/exportar-json">/exportar-json</a>
                <a class="list-group-item" href="/exportar-csv">/exportar-csv</a>
            </div>
        </div>
        <div class="col-md-4">
            <h5>🧮 Simulador Atuarial</h5>
            <div class="list-group">
                <a class="list-group-item" href="/simular/45/2/100000">/simular/&lt;idade&gt;/&lt;sinistros&gt;/&lt;veículo&gt;</a>
            </div>
        </div>
    </div>
    """

    return pagina("Dashboard de Pricing e Atuaria", cards + menu)
#=============================================================
#   DADOS
#=============================================================

@app.route("/clientes")
def clientes():
    #Retorna a base completa em json (lista de dicionarios)
    return jsonify(df.to_dict(orient="records"))

@app.route("/cliente/<nome>")
def cliente(nome):
    #Busca um cliente pelo nome E: 'cliente/Cliente_15'
    resultado = df[df["cliente"] == nome]
    if resultado.empty:
        return jsonify({"erro": f"O cliente '{nome}' não foi encontrado"}), 404
    return jsonify(resultado.to_dict(orient="records")[0])

@app.route("/tabela")
def tabela():
    #Mostra os 100 primeiros clientes em uma tabela HTML
    html= df.head(100).to_html(
        classes = "table table-striped table-hover table-sm",
        index = False
    )
    return pagina("Primeiros 100 clientes:", html)

#=============================================================
#   ANALISES (PANDAS)
#=============================================================

@app.route("/estatisticas")
def estatisticas():
    return jsonify({
        "quantidade_clientes": int(len(df)),
        "idade_media": round(float(df["idade"].mean()),1),
        "premio_medio": round(float(df["premio"].mean()),2),
        "premio_maximo": round(float(df["premio"].max()),2),
        "premio_minimo": round(float(df["premio"].min()),2),
        "sinistros_totais": int(df["sinistros"].sum()),
        "media_sinistros_por_cliente": round(float(df["sinistros"].mean()),2)
    })

@app.route("/ranking")
def ranking():
    #top = df.sort_values(by="premio, ascending=False").head.(20)
    top = (df.nlargest(20, 'premio'))
    return jsonify (top.to_dict(orient="records"))
    
@app.route("/alto-risco")
def alto_risco():
    #Clientes com 3 ou mais sinistros {filtro booleano}
    grupo = df[df["sinistros"]>= 3]
    return jsonify({
        "quantidade": int(len(grupo)),
        "percentual_da_carteira": round(len(grupo)/len(df) * 100,1),
        "premio_medio_do_grupo": round(float(grupo["premio"].mean()),2),
        "clientes": grupo.to_dict(orient="records")
    })

@app.route("/premium")
def prmeium():
    #Clientes com premio acima de 7000
    grupo = df[df["premio"]> 7000]
    return jsonify({
        "quantidade": int(len(grupo)),
        "clientes": grupo.to_dict(orient="records")
    })

@app.route("/faixas")
def faixas():
    #segmentação da carteira por faixa etária (usaremos o cut)
    grupos = pd.cut(
        #coluna que possui as idades dos clientes
        df["idade"],
        #define os nomes que serão exibidos para cada faixa (etiquetas)
        bins= [17, 30, 40, 50, 60, 120],
        labels= ["18-30","31-40","41-50", "52-60","60+"]
    )
    #agrupamos os dados pelas faixas, e calculamos duas metricas (contagem e média) sobre a coluna de premio
    contagem= df.groupby(grupos,observed=True)["premio"].agg(["count","mean"])
    #cria um dicionario para montar o json da reposta
    resultado = {
        #converte o nome da faixa para uma string
        str(faixa): {
            "clientes": int(linha["count"]),
            "premio_medio": round(float(linha["mean"]),2)
        }
        #percorre todas as linhas do agrupamento
        for faixa, linha in contagem.iterrows()
    }

    return jsonify(resultado)

#=============================================================
#   APIs EXTERNAS (REQUEST)
#=============================================================

@app.route("/cep/<cep>")
def consulta_cep(cep):
    #consulta o endereço na api publica Via CEP. Ex: /cep/01001000
    url = f"http://viacep.com.br/ws/{cep}/json/"
    resposta = requests.get(url,timeout=10)
    return jsonify(resposta.json())

@app.route("/ibge/<nome>")
def consulta_ibge(nome):
    #frequencia do um nome no censo do ibge Ex: /ibge/maria
    url = f"https://servicodados.ibge.gov.br/api/v2/censos/nomes/{nome}"
    resposta = requests.get(url, timeout=10)
    return jsonify(resposta.json())

#=============================================================
#   EXPORTAÇÃO
#=============================================================

@app.route("/exportar-json")
def exportar_json():
    caminho = "exportacoes/clientes.json"
    dados = df.to_dict(orient= "records")
    #abre o arquivo em modo de escrita "w" 
    #o utf permite usar caracteres especiais, como acentos e etc. (Padrão PT-BR)
    with open(caminho, "w", encoding="utf-8") as arquivo:
        #salva os dados em json, o indent-4 deixa o arquivo organizado
        #já o ensure_ascii= False preserva os acentos
        json.dump(dados, arquivo,indent=4,ensure_ascii=False)
    return jsonify({"Mensagem":f"{caminho} gerado com {len(dados)} registros."})

@app.route("/exportar-csv")
def exportar_csv():
    caminho = "exportacoes/clientes_exportados.csv"
    df.to_csv(caminho,index=False, encoding="utf-8-sig")
    return jsonify({"Mensagem":f"{caminho} gerado com {len(df)} registros."})

#=============================================================
#   GRAFICOS MAPLOTLIB
#=============================================================

@app.route("/grafico-histograma")
def grafico_histograma():
    plt.figure(figsize=(10,5))
    plt.hist(
        df["premio"],
        bins=20,
        color="#1f77b4", 
        edgecolor="white"
    )
    plt.title("Distribuição do Prêmio")
    plt.xlabel("Valor do prêmio (R$)")
    plt.ylabel("Quantidade de clientes")
    plt.tight_layout()
    plt.savefig("static/histograma.png", dpi=110)
    plt.close()

    return pagina_grafico(
        "Histograma de prêmios",
        "histograma.png",
        "Onde está concentrada a carteira?"
    )

@app.route("/grafico-scatter")
def grafico_scatter():
    plt.figure(figsize=(10,5))
    dispersao = plt.scatter(
        df["veiculo"],
        df["premio"],
        c = df["sinistros"],
        cmap="RdYlGn_r",
        alpha= 0.7
    )
    plt.colorbar(dispersao, label="Sinistros")
    plt.title("Valor do veiculo x premio")
    plt.xlabel("Valor do veiculo (R$)")
    plt.ylabel("Premio (R$)")
    plt.tight_layout()
    plt.savefig("static/scatter.png", dpi=120)
    plt.close()
    return  pagina_grafico(
        "ScatterPlot: Veiculo x Premio",
        "scatter.png",
        "Relação quase linear entre valor do veiculo e premio, a cor mostra o efeito dos sinistros deslocando o preço para cima"
    )
    
@app.route("/grafico-boxplot")
def grafico_boxplot():
    plt.figure(figsize=(10,5))
    plt.boxplot(column="premio", by = "sinistros", grid=False)
    plt.suptitle()
    plt.title("Premio por quantidade de sinistros")
    plt.xlabel("Sinistros")
    plt.ylabel("Premio (R$)")
    plt.tight_layout()
    plt.savefig("static/boxplot.png", dpi=110)
    plt.close()
    return pagina_grafico(
        "Boxplot: Premio x Sinistros",
        "boxplot.png",
        "Cada sinistro adicional desloca a mediana do premio."
    )

@app.route("/grafico-sinistros")
def grafico_sinistro():
    contagem = df["sinistros"].value_counts().sort_index()
    plt.figure(figsize=(10,5))
    plt.bar(contagem.index,contagem.values, color="#d62728", edgecolor = "white")
    plt.title("Distribuição da Quantidade de Sinistros")
    plt.xlabel("Numero de sinistros")
    plt.ylabel("Numero de clientes")
    plt.tight_layout()
    plt.savefig("static/sinistros.png", dpi=110)
    plt.close()
    return pagina_grafico(
        "Distribuição de Sinistros",
        "sinistros.png",
        "Sistribuição de poisson ( nodelo classico de frequencia de sinistros em atuaria )"
    )

@app.route("/grafico-correlacao")
def grafico_correlacao():
    # calcula a correção entre todas as colunas numericas
    corr = df[colunas_numericas].corr()
    plt.figure(figsize=(8,7))
    #exibe a matriz com mapa de calor
    #cmap define as cores
    #Vermelho: Negativa/ Amarelo: Neutro / Verde: Positivo
    plt.imshow(corr, cmap="RdYlGn", vmin=-1,vmax=1)
    plt.colorbar(label="Correlação")
    plt.xticks(range(len(corr)), corr.columns, rotation=45, ha="right")
    plt.yticks(range(len(corr)), corr.columns)
    #percorre todas as posições da matrix
    for i in range(len(corr)):
        #percorre todas as colunas da matrix
        for j in range (len(corr)):
            #escreve o valor da correlação dentro de cada celula!
            plt.text(j, i, f"{corr.iloc[i, j]:.2f}", ha = "center", va = "center")
    plt.title("Matriz de Correlação")
    #ajusta automaticamente os espaçamentos do grafico

    plt.tight_layout()
    plt.savefig("static/correlacao.png", dpi=110)
    plt.close()
    return pagina_grafico(
        "Matriz de correlação",
        "correlacao.png",
        "Quais variaveis mais influenciam o premio?"
    )

#=============================================================
#   SIMULADOR ATUARIAL
#=============================================================

@app.route("/simular/<int:idade>/<int:sinistros>/<int:veiculo>")
def simular(idade, sinistros, veiculo):
    premio = 500 + idade * 15 + sinistros * 500 + veiculo * 0.02
    return jsonify({
        "idade":idade,
        "sinistros":sinistros,
        "valor_veiculo":veiculo,
        "premio_estimado": round(premio,2)
    })

#=============================================================
#   MAIN
#=============================================================

if __name__ == "__main__":
    app.run(host="0.0.0.0",port="5000",debug=True)

