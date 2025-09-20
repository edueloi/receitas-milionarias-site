from flask import Flask, render_template, abort, request, session, redirect, url_for, flash
from functools import wraps
from collections import defaultdict
from math import ceil
import json, math

app = Flask(__name__)
app.config['SECRET_KEY'] = 'uma-chave-secreta-muito-segura'

# ---------------- Mock DB ----------------
MARKETING_STATS = {
    "total_affiliates": 1273,
    "total_commissions": 215450.80,
    "avg_commission": 14.95
}

# regras do afiliado (plano 29,90 e recorrência 9,90/mês por assinatura ativa indicada)
AFFILIATE_RULES = {
    "plan_price": 29.90,
    "recurring_commission": 9.90
}

USERS_DB = {
    "1": {"id": "1", "name": "Eduardo Eloi", "email": "afiliado@exemplo.com", "password": "123456"}
}
CATEGORIES_DB = {
    "1": {"id": "1", "name": "Jantar Rápido"},
    "2": {"id": "2", "name": "Almoço"},
    "3": {"id": "3", "name": "Sobremesas"}
}
RECIPES_DB = {
    "1": {
        "id": "1",
        "user_id": "1",
        "title": "Salada Fresca de Verão",
        "category_id": "1",
        "image_url": "/static/images/salada-verao.jpg",

        # metadados
        "difficulty": "Fácil",
        "servings": "2",
        "prep_time": "10 min",
        "cook_time": "0 min",
        "total_time": "15 min",
        "time": "15 min",  # compatibilidade com layouts antigos
        "keywords": ["salada", "leve", "rápida", "verão"],

        # ingredientes
        "ingredients": [
            {"item": "Alface romana (2 xícaras)"},
            {"item": "Tomate-cereja (1 xícara)"},
            {"item": "Pepino em meia-lua (1 xícara)"},
            {"item": "Azeite (2 colheres de sopa)", "link": "https://amzn.to/exemplo-azeite"},
            {"item": "Suco de limão (1 colher de sopa)"},
            {"item": "Sal e pimenta a gosto"}
        ],

        # modo de preparo (com timers e dicas opcionais)
        "instructions": [
            {"text": "Lave e seque bem todos os vegetais.", "time_min": 5, "tip": "Secar bem evita que a salada fique aguada."},
            {"text": "Em um potinho, misture azeite, suco de limão, sal e pimenta para fazer o molho.", "time_min": 3},
            {"text": "Em uma tigela, junte os vegetais, regue com o molho e envolva delicadamente. Sirva imediatamente.", "time_min": 2}
        ],

        # valor nutricional por porção (mock)
        "nutrition": {
            "calories": "120",
            "protein": "3 g",
            "carbs": "8 g",
            "fat": "9 g",
            "fiber": "2 g",
            "sugar": "3 g",
            "sodium": "150 mg"
        }
    },

    "2": {
        "id": "2",
        "user_id": "1",
        "title": "Macarrão ao Pesto",
        "category_id": "2",
        "image_url": "/static/images/macarrao-pesto.jpg",

        "difficulty": "Fácil",
        "servings": "2-3",
        "prep_time": "10 min",
        "cook_time": "12–15 min",
        "total_time": "25 min",
        "time": "25 min",
        "keywords": ["massa", "manjericão", "italiana", "rápida"],

        "ingredients": [
            {"item": "Massa curta (250 g)"},
            {"item": "Manjericão (1 xícara)"},
            {"item": "Parmesão ralado (1/2 xícara)"},
            {"item": "Nozes ou pinoli (1/4 xícara)"},
            {"item": "Azeite (1/3 xícara)"},
            {"item": "Alho (1 dente)"},
            {"item": "Sal e pimenta a gosto"}
        ],

        "instructions": [
            {"text": "Cozinhe a massa em água fervente salgada até ficar al dente. Reserve 1/2 xícara da água do cozimento e escorra.", "time_min": 10, "tip": "A água do cozimento ajuda a emulsionar o pesto."},
            {"text": "No processador, bata manjericão, parmesão, nozes, alho e azeite até formar um creme. Ajuste sal e pimenta.", "time_min": 5},
            {"text": "Misture o pesto à massa ainda quente, adicionando aos poucos a água do cozimento até ficar bem cremoso.", "time_min": 2}
        ],

        "nutrition": {
            "calories": "520",
            "protein": "14 g",
            "carbs": "48 g",
            "fat": "32 g",
            "fiber": "3 g",
            "sugar": "3 g",
            "sodium": "310 mg"
        }
    },

    "3": {
        "id": "3",
        "user_id": "1",
        "title": "Torta de Amêndoas",
        "category_id": "3",
        "image_url": "/static/images/torta-amendoas.jpg",

        "difficulty": "Médio",
        "servings": "8 fatias",
        "prep_time": "15 min",
        "cook_time": "35–40 min",
        "total_time": "50 min",
        "time": "50 min",
        "keywords": ["sobremesa", "sem glúten", "amêndoas"],

        "ingredients": [
            {"item": "Farinha de amêndoas (2 xícaras)"},
            {"item": "Ovos (3 unid.)"},
            {"item": "Açúcar (1 xícara)"},
            {"item": "Manteiga derretida (80 g)"},
            {"item": "Raspas de limão (1 colher de chá)"}
        ],

        "instructions": [
            {"text": "Pré-aqueça o forno a 180ºC. Unte e enfarinhe levemente uma forma de 22–24 cm.", "time_min": 5},
            {"text": "Misture farinha de amêndoas, açúcar, ovos, manteiga derretida e raspas até obter massa homogênea.", "time_min": 7, "tip": "Não bata demais para a torta não ficar pesada."},
            {"text": "Despeje na forma e asse por 35–40 min, até dourar e passar no teste do palito.", "time_min": 38},
            {"text": "Deixe amornar, desenforme e finalize com açúcar de confeiteiro, se desejar.", "time_min": 5}
        ],

        "nutrition": {
            "calories": "340",
            "protein": "8 g",
            "carbs": "28 g",
            "fat": "22 g",
            "fiber": "3 g",
            "sugar": "22 g",
            "sodium": "70 mg"
        }
    },

    "4": {
        "id": "4",
        "user_id": "1",
        "title": "Frango Grelhado",
        "category_id": "1",
        "image_url": "/static/images/frango-grelhado.jpg",

        "difficulty": "Fácil",
        "servings": "2",
        "prep_time": "5 min",
        "cook_time": "8–10 min",
        "total_time": "20 min",
        "time": "20 min",
        "keywords": ["proteína", "fit", "rápido", "frango"],

        "ingredients": [
            {"item": "Peitos de frango (2 unid.)"},
            {"item": "Azeite (1 colher de sopa)"},
            {"item": "Alho amassado (1 dente)"},
            {"item": "Páprica (1 colher de chá)"},
            {"item": "Sal e pimenta a gosto"}
        ],

        "instructions": [
            {"text": "Tempere o frango com azeite, alho, páprica, sal e pimenta. Deixe pegar sabor por alguns minutos.", "time_min": 5, "tip": "Se tiver tempo, deixe marinando 20–30 min."},
            {"text": "Aqueça bem uma frigideira ou grelha. Sele o frango por 4–5 min de cada lado, até dourar e cozinhar por completo.", "time_min": 9},
            {"text": "Retire, deixe descansar por 3 min e sirva.", "time_min": 3, "tip": "O descanso mantém os sucos dentro da carne."}
        ],

        "nutrition": {
            "calories": "260",
            "protein": "38 g",
            "carbs": "1 g",
            "fat": "11 g",
            "fiber": "0 g",
            "sugar": "0 g",
            "sodium": "220 mg"
        }
    }
}

EARNINGS_DB = {
    "1": {"id": "1", "user_id": "1", "recipe_id": "2", "date": "2025-05-15", "amount": 12.50, "type": "commission"},
    "2": {"id": "2", "user_id": "1", "recipe_id": "3", "date": "2025-06-18", "amount": 25.00, "type": "commission"},
    "3": {"id": "3", "user_id": "1", "recipe_id": "2", "date": "2025-06-22", "amount": 12.50, "type": "commission"},
    "4": {"id": "4", "user_id": "1", "recipe_id": None, "date": "2025-07-25", "amount": 30.00, "type": "withdrawal"},
    "5": {"id": "5", "user_id": "1", "recipe_id": "4", "date": "2025-07-28", "amount": 7.80, "type": "commission"}
}

# --------------- Helpers -----------------
def get_user_recipes():
    user_id = session.get('user_id')
    if not user_id:
        return []
    user_recipes = []
    for recipe in RECIPES_DB.values():
        if recipe['user_id'] == user_id:
            recipe['category_name'] = CATEGORIES_DB.get(recipe['category_id'], {}).get('name', 'Sem Categoria')
            user_recipes.append(recipe)
    return user_recipes

def get_user_earnings():
    user_id = session.get('user_id')
    if not user_id:
        return [], {}
    user_earnings, total_earnings, total_withdrawals = [], 0, 0
    for earning in EARNINGS_DB.values():
        if earning['user_id'] == user_id:
            if earning.get('recipe_id'):
                recipe = RECIPES_DB.get(earning['recipe_id'])
                earning['recipe_title'] = recipe['title'] if recipe else 'Receita Removida'
            else:
                earning['recipe_title'] = 'Saque Manual'
            user_earnings.append(earning)
            if earning['type'] == 'commission':
                total_earnings += earning['amount']
            elif earning['type'] == 'withdrawal':
                total_withdrawals += earning['amount']
    totals = {"total_earnings": total_earnings, "available_balance": total_earnings - total_withdrawals}
    user_earnings.sort(key=lambda x: x['date'], reverse=True)
    return user_earnings, totals

def get_categories_with_recipe_count():
    recipe_counts = defaultdict(int)
    for recipe in RECIPES_DB.values():
        recipe_counts[recipe['category_id']] += 1
    categories_list = []
    for cat_id, category in CATEGORIES_DB.items():
        categories_list.append({'id': cat_id, 'name': category['name'], 'recipe_count': recipe_counts[cat_id]})
    return categories_list

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Você precisa fazer login para acessar esta página.', 'warning')
            return redirect('http://localhost:3000/authentication/sign-in')
        return f(*args, **kwargs)
    return decorated_function

def get_public_stats(use_marketing=True):
    if use_marketing:
        return MARKETING_STATS
    total_affiliates = len(USERS_DB)
    total_commissions = sum(e['amount'] for e in EARNINGS_DB.values() if e['type'] == 'commission')
    return {
        "total_affiliates": total_affiliates,
        "total_commissions": round(total_commissions, 2),
        "avg_commission": 14.95
    }

# --------------- Routes -------------------
@app.route('/')
def home_page():
    stats = get_public_stats()
    return render_template('index.html', recipes=RECIPES_DB.values(), stats=stats, affiliate=AFFILIATE_RULES)

@app.route('/receitas')
def receitas_lista():
    q = (request.args.get('q') or "").strip().lower()
    cat = (request.args.get('cat') or "").strip()

    items = []
    for r in RECIPES_DB.values():
        if q and q not in r['title'].lower():
            continue
        if cat and r['category_id'] != cat:
            continue
        r2 = dict(r)
        r2['category_name'] = CATEGORIES_DB.get(r['category_id'], {}).get('name', 'Sem Categoria')
        items.append(r2)

    items.sort(key=lambda x: x['title'])

    # paginação
    page = max(1, int(request.args.get('page', 1)))
    per_page = 6
    pages = max(1, ceil(len(items) / per_page))
    start, end = (page - 1) * per_page, (page - 1) * per_page + per_page
    page_items = items[start:end]

    categories = [{'id': cid, 'name': c['name']} for cid, c in CATEGORIES_DB.items()]
    return render_template(
        'receitas.html',
        recipes=page_items, page=page, pages=pages,
        q=q, cat=cat, categories=categories,
        affiliate=AFFILIATE_RULES
    )

@app.route('/receita/<recipe_id>')
def recipe_page(recipe_id):
    recipe = RECIPES_DB.get(recipe_id)
    if not recipe: abort(404)
    # (se faltar algum campo em alguma receita, garante estrutura)
    recipe.setdefault('ingredients', [])
    recipe.setdefault('instructions', [])
    return render_template('receita.html', recipe=recipe, affiliate=AFFILIATE_RULES)


@app.route('/login', methods=['GET', 'POST'])
def login_page():
    if request.method == 'POST':
        email, password = request.form.get('email'), request.form.get('password')
        user = next((u for u in USERS_DB.values() if u['email'] == email), None)
        if user and user['password'] == password:
            session['user_id'], session['user_name'] = user['id'], user['name']
            flash('Login realizado com sucesso!', 'success')
            return redirect(url_for('dashboard_overview'))
        else:
            flash('E-mail ou senha incorretos.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Você saiu da sua conta.', 'info')
    return redirect(url_for('home_page'))

# ---- Dashboard (como estava) ----
@app.route('/dashboard')
@login_required
def dashboard_overview():
    user_recipes = get_user_recipes()

    # ganhos + extrato recente
    user_earnings, totals = get_user_earnings()
    recent_earnings = user_earnings[:5]

    # rótulos/valores do gráfico de linha (mock igual ao seu)
    chart_labels = ["Mar", "Abr", "Mai", "Jun", "Jul"]
    chart_data = [55.40, 42.10, 88.90, 75.00, totals.get('available_balance', 0)]

    # top 3 (mock)
    top_recipes = [
        {"id": "2", "title": "Macarrão ao Pesto", "image_url": RECIPES_DB["2"]["image_url"], "views": 2350, "earnings": 155.75},
        {"id": "3", "title": "Torta de Amêndoas", "image_url": RECIPES_DB["3"]["image_url"], "views": 1890, "earnings": 122.50},
        {"id": "4", "title": "Frango Grelhado", "image_url": RECIPES_DB["4"]["image_url"], "views": 1523, "earnings": 98.40},
    ]

    # distribuição por categoria (contagem das receitas do usuário)
    from collections import Counter
    counts = Counter([r['category_id'] for r in user_recipes])
    categories_labels = [CATEGORIES_DB[cid]['name'] for cid in counts.keys()]
    categories_values = list(counts.values())

    current_month_label = chart_labels[-1] if chart_labels else ""

    return render_template(
        'dashboard/overview.html',
        total_recipes=len(user_recipes),
        earnings_month=totals.get('available_balance', 0),
        chart_labels=json.dumps(chart_labels),
        chart_data=json.dumps(chart_data),
        top_recipes=top_recipes,
        current_month_label=current_month_label,
        recent_earnings=recent_earnings,
        categories_labels=json.dumps(categories_labels),
        categories_values=json.dumps(categories_values),
        totals=totals
    )


@app.route('/dashboard/receitas')
@login_required
def dashboard_recipes():
    user_recipes = get_user_recipes()
    return render_template('dashboard/recipes.html', recipes=user_recipes)

@app.route('/dashboard/ganhos')
@login_required
def dashboard_earnings():
    user_earnings, totals = get_user_earnings()
    return render_template('dashboard/ganhos.html', earnings=user_earnings, totals=totals)

@app.route('/dashboard/categorias')
@login_required
def dashboard_categories():
    categories_with_count = get_categories_with_recipe_count()
    return render_template('dashboard/categorias.html', categories=categories_with_count)

if __name__ == '__main__':
    app.run(debug=True)
