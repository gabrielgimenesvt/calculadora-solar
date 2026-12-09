from flask import Flask, render_template, request
from calculadora import CIDADES, dimensionar

app = Flask(__name__)


@app.template_filter("brl")
def brl(valor, casas=2):
    """Formata 1234.5 como 1.234,50"""
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def numero(texto):
    """Aceita '0,95' ou '0.95' e devolve float."""
    try:
        return float(texto.replace(",", "."))
    except ValueError:
        raise ValueError("Digite apenas números.")


@app.route("/", methods=["GET", "POST"])
def index():
    form = {"consumo": "", "cidade": "Piracicaba - SP",
            "tarifa": "0,95", "ligacao": "monofasico"}
    resultado = erro = None

    if request.method == "POST":
        form = {k: request.form.get(k, "") for k in form}
        try:
            resultado = dimensionar(
                consumo_kwh=numero(form["consumo"]),
                cidade=form["cidade"],
                tarifa=numero(form["tarifa"]),
                ligacao=form["ligacao"],
            )
        except ValueError as e:
            erro = str(e)

    return render_template("index.html", cidades=CIDADES,
                           form=form, r=resultado, erro=erro)


if __name__ == "__main__":
    app.run(debug=True)
