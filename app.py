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
Arquivo 3: templates/index.html

Commit: Adiciona página do formulário
No campo de nome, digite templates/ (a pasta se cria quando você digita a barra) e depois index.html.

html
<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Calculadora solar</title>
  <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
<main>
  <h1>Calculadora solar</h1>
  <p class="intro">Descubra o tamanho do sistema fotovoltaico para zerar sua conta de luz.</p>

  <form method="post">
    <label>Consumo médio mensal (kWh)
      <input name="consumo" value="{{ form.consumo }}" placeholder="Ex.: 450" required>
    </label>

    <label>Cidade
      <select name="cidade">
        {% for c in cidades %}
        <option value="{{ c }}" {{ 'selected' if c == form.cidade }}>{{ c }}</option>
        {% endfor %}
      </select>
    </label>

    <div class="linha">
      <label>Tarifa (R$/kWh)
        <input name="tarifa" value="{{ form.tarifa }}" required>
      </label>
      <label>Ligação
        <select name="ligacao">
          <option value="monofasico" {{ 'selected' if form.ligacao == 'monofasico' }}>Monofásica</option>
          <option value="bifasico" {{ 'selected' if form.ligacao == 'bifasico' }}>Bifásica</option>
          <option value="trifasico" {{ 'selected' if form.ligacao == 'trifasico' }}>Trifásica</option>
        </select>
      </label>
    </div>

    <button type="submit">Calcular</button>
  </form>

  {% if erro %}<p class="erro">{{ erro }}</p>{% endif %}

  {% if r %}
  <section class="resultado">
    <p class="destaque">{{ r.kwp|brl }} <span>kWp</span></p>
    <p class="sub">{{ r.paineis }} painéis de {{ r.potencia_painel_wp }} Wp · cerca de {{ r.area_m2|brl(1) }} m²</p>
    <dl>
      <div><dt>Geração mensal</dt><dd>{{ r.geracao_mensal|brl(0) }} kWh</dd></div>
      <div><dt>Geração anual</dt><dd>{{ r.geracao_anual|brl(0) }} kWh</dd></div>
      <div><dt>Economia mensal</dt><dd>R$ {{ r.economia_mensal|brl }}</dd></div>
      <div><dt>Investimento estimado</dt><dd>R$ {{ r.investimento|brl(0) }}</dd></div>
      <div><dt>Retorno (payback)</dt><dd>{{ r.payback_anos|brl(1) }} anos</dd></div>
    </dl>
    <p class="nota">Estimativa simplificada: irradiação média de {{ r.hsp|brl(1) }} kWh/m²/dia, desempenho de 80% e R$ 4.500 por kWp. Um projeto real exige visita técnica.</p>
  </section>
  {% endif %}
</main>
</body>
</html>
