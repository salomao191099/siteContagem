from flask import Flask, render_template, request
import pandas as pd
import re

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():

    contagem_ec = None
    contagem_ko = None

    if request.method == 'POST':

        arquivo = request.files['arquivo']

        df = pd.read_excel(arquivo, header=None)

        # ================= EC =================
        coluna_ec = df.iloc[:,10].fillna('Sem Valor').replace('-', 'Sem Valor')

        lista_ec = []

        for valor in coluna_ec:

            if valor == 'Sem Valor':
                lista_ec.append('Sem Valor')
                continue

            encontrados = re.findall(r'\d+(?:\.\d+)+', str(valor))

            if encontrados:
                lista_ec.extend(encontrados)
            else:
                lista_ec.append('Sem Valor')

        contagem_ec = pd.Series(lista_ec).value_counts().reset_index()
        contagem_ec.columns = ['EC', 'Quantidade']

        # ================= KO =================
        lista_ko = []

        for i in range(df.shape[0]):

            valor = df.iloc[i, 11]

            if pd.isna(valor) or str(valor).strip() == '-':

                encontrou = False

                for j in range(df.shape[1]):

                    texto = str(df.iloc[i, j])
                    kos = re.findall(r'ko:K\d+', texto)

                    if kos:
                        lista_ko.extend(kos)
                        encontrou = True
                        break

                if not encontrou:
                    lista_ko.append('Sem Valor')

            else:
                kos = re.findall(r'ko:K\d+', str(valor))

                if kos:
                    lista_ko.extend(kos)
                else:
                    lista_ko.append('Sem Valor')

        contagem_ko = pd.Series(lista_ko).value_counts().reset_index()
        contagem_ko.columns = ['KO', 'Quantidade']

        contagem_ec = contagem_ec.to_html(index=False)
        contagem_ko = contagem_ko.to_html(index=False)

    return render_template('index.html',
                           tabela_ec=contagem_ec,
                           tabela_ko=contagem_ko)


if __name__ == '__main__':
    app.run(debug=True)