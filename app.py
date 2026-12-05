import os
import json
from flask import Flask, render_template, request, Response, abort, url_for
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key")


def load_digest_data():
    """Загружает список нейросетей из JSON-файла-базы данных"""
    json_path = os.path.join(app.root_path, 'data.json')
    if not os.path.exists(json_path) or os.path.getsize(json_path) == 0:
        return []
    with open(json_path, 'r', encoding='utf-8') as f:
        return json.load(f)


@app.route('/b238bb2c00da1224d5d7d3f2dd896277.txt')
def timeweb_verify():
    """Файл подтверждения прав на домен для Timeweb Cloud"""
    static_path = os.path.join(app.root_path, 'static', 'b238bb2c00da1224d5d7d3f2dd896277.txt')
    if os.path.exists(static_path):
        with open(static_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return content, 200, {'Content-Type': 'text/plain; charset=utf-8'}
    return 'Not found', 404

@app.route('/yandex_851cea0e12126c27.html')
def yandex_verify():
    """Подтверждение прав на сайт для Яндекс.Вебмастера"""
    html = (
        '<html><head><meta http-equiv="Content-Type" content="text/html; charset=UTF-8">'
        '</head><body>Verification: 851cea0e12126c27</body></html>'
    )
    return Response(html, mimetype='text/html; charset=utf-8')

@app.route('/robots.txt')
def robots_txt():
    """Правила индексации для Яндекса и Google"""
    sitemap_url = url_for('sitemap_xml', _external=True)
    lines = [
        "User-agent: *",
        "Allow: /",
        f"Sitemap: {sitemap_url}"
    ]
    return Response("\n".join(lines), mimetype='text/plain; charset=utf-8')


@app.route('/sitemap.xml')
def sitemap_xml():
    """Динамическая карта сайта для поисковых систем"""
    cards = load_digest_data()
    pages = [
        {"loc": url_for('index', _external=True), "priority": "1.0", "changefreq": "daily"},
        {"loc": url_for('start', _external=True), "priority": "0.9", "changefreq": "weekly"},
    ]
    for card in cards:
        pages.append({
            "loc": url_for('tool_detail', tool_id=card['id'], _external=True),
            "priority": "0.8",
            "changefreq": "weekly"
        })

        xml_items = ['<?xml version="1.0" encoding="UTF-8"?>',
                 '<urlset xmlns="http://' + 'www.sitemaps.org/schemas/sitemap/0.9">']

    for page in pages:
        xml_items.append(
            f"  <url>\n"
            f"    <loc>{page['loc']}</loc>\n"
            f"    <changefreq>{page['changefreq']}</changefreq>\n"
            f"    <priority>{page['priority']}</priority>\n"
            f"  </url>"
        )
    xml_items.append('</urlset>')
    return Response("\n".join(xml_items), mimetype='application/xml; charset=utf-8')


@app.route('/tool/<int:tool_id>')
def tool_detail(tool_id):
    """Отдельная SEO-страница для каждой нейросети или курса"""
    cards = load_digest_data()
    card = next((c for c in cards if c.get('id') == tool_id), None)
    if not card:
        abort(404)

    related = [
        c for c in cards
        if c.get('tag') == card.get('tag') and c.get('id') != tool_id
    ][:3]

    return render_template('tool.html', card=card, related=related)


@app.route('/start')
def start():
    """Посадочная страница «Маршрут старта»"""
    return render_template('start.html')


@app.route('/')
def index():
    cards = load_digest_data()
    total_cards = len(cards)

    tag_names = []
    for card in cards:
        name = card.get("tag_name") or card.get("tag")
        if name and name not in tag_names:
            tag_names.append(name)

    return render_template(
        'index.html',
        cards=cards,
        total_cards=total_cards,
        tag_names=tag_names
    )


if __name__ == '__main__':
    app.run(debug=True)
