#!/usr/bin/env python3
"""Gera o site do Cam Vault: início, ajuda, privacidade e termos, em português e inglês.

Os textos longos ficam em textos/<língua>-<página>.md. Uso: python3 build.py AAAA-MM-DD [--loja]
A data é a de vigência da política e dos termos. Com --loja, a página inicial mostra o selo da App Store.
"""
import html, re, sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
BASE = "https://oviniciusramosp.github.io/apps/cam-vault"
STORE = "https://apps.apple.com/app/id6851426143"
EMAIL = "hello@viniciusramos.com"
MONTHS = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
WHEN = date.fromisoformat(sys.argv[1])
IN_STORE = "--loja" in sys.argv

L = {
    "pt": dict(
        html="pt-BR", other="en", other_name="English", badge="pt-br", badge_alt="Baixar na App Store",
        date=f"{WHEN.day} de {MONTHS[WHEN.month - 1]} de {WHEN.year}",
        nav={"help": "Ajuda", "privacy": "Privacidade", "terms": "Termos"},
        title="Cam Vault: Cofre de Fotos e Vídeos para iPhone e iPad",
        headline="Suas Fotos em um Cofre Gratuito",
        lead="O Cam Vault guarda fotos, vídeos, PDFs e notas cifrados no seu iPhone ou iPad. Sem anúncios, sem assinatura e sem conta.",
        features=[
            ("100% Gratuito", "Não existe versão paga nem compra dentro do app. Todos os recursos estão liberados."),
            ("Vault do Ladrão", "Se alguém obrigar você a abrir o app, a segunda senha abre outro vault, com o que você escolheu deixar ali."),
            ("Criptografia AES-256", "Fotos, vídeos, nomes e pastas ficam cifrados. Só você abre, e nem nós temos acesso."),
            ("Câmera de Disfarce", "Se você ativar, o app bloqueado abre como uma câmera com 29 filtros, que tira fotos de verdade."),
            ("Editor de Fotos", "Corte, gire e ajuste luz e cor sem tirar a foto do vault. O original fica guardado."),
            ("Navegador Privado", "Bloqueia anúncios e apaga histórico, cookies e logins quando o vault é bloqueado."),
        ]),
    "en": dict(
        html="en", other="pt", other_name="Português", badge="en-us", badge_alt="Download on the App Store",
        date=f"{WHEN:%B} {WHEN.day}, {WHEN.year}",
        nav={"help": "Help", "privacy": "Privacy", "terms": "Terms"},
        title="Cam Vault: Private Photo and Video Vault for iPhone and iPad",
        headline="Your Photos in a Free Vault",
        lead="Cam Vault keeps photos, videos, PDFs and notes encrypted on your iPhone or iPad. No ads, no subscription and no account.",
        features=[
            ("100% Free", "There is no paid version and no in-app purchase. Every feature is unlocked."),
            ("Decoy Vault", "If someone forces you to open the app, the second passcode opens another vault, with what you chose to leave there."),
            ("AES-256 Encryption", "Photos, videos, names and folders are encrypted. Only you can open them, and we have no access either."),
            ("Camera Disguise", "Turn it on and the locked app opens as a camera with 29 filters that takes real photos."),
            ("Photo Editor", "Crop, rotate and adjust light and color without taking the photo out of the vault. The original is kept."),
            ("Private Browser", "Blocks ads and erases history, cookies and logins when the vault locks."),
        ]),
}


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return text.replace(EMAIL, f'<a href="mailto:{EMAIL}">{EMAIL}</a>')


def markdown(source):
    out = []
    for block in source.strip().split("\n\n"):
        lines = block.split("\n")
        if heading := re.match(r"(#+) (.+)", block):
            level = len(heading[1])
            out.append(f"<h{level}>{inline(heading[2])}</h{level}>")
        elif block.startswith("|"):
            head, *rows = [[inline(c.strip()) for c in line.strip("|").split("|")] for line in lines]
            out.append('<div class="table"><table><thead><tr>' + "".join(f'<th scope="col">{c}</th>' for c in head) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f'<td data-label="{head[i]}">{c}</td>' for i, c in enumerate(row)) + "</tr>" for row in rows)
                       + "</tbody></table></div>")
        elif re.match(r"- |\d+\. ", block):
            tag = "ul" if block.startswith("- ") else "ol"
            out.append(f"<{tag}>" + "".join("<li>" + inline(re.sub(r"^(- |\d+\. )", "", line)) + "</li>" for line in lines) + f"</{tag}>")
        else:
            out.append(f"<p>{inline(block)}</p>")
    return "\n".join(out)


def page(lang, name, title, description, body):
    t = L[lang]
    path = f"{name}/" if name else ""
    root = "../../" if name else "../"
    current = lambda key: ' aria-current="page"' if key == name else ""
    links = "\n".join(f'<a href="{root}{lang}/{key}/"{current(key)}>{label}</a>' for key, label in t["nav"].items())
    target = HERE / lang / path / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(f"""<!doctype html>
<html lang="{t['html']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{BASE}/{lang}/{path}">
<link rel="alternate" hreflang="{t['html']}" href="{BASE}/{lang}/{path}">
<link rel="alternate" hreflang="{L[t['other']]['html']}" href="{BASE}/{t['other']}/{path}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:image" content="{BASE}/img/icon.png">
{'<meta name="apple-itunes-app" content="app-id=6851426143">' if IN_STORE else ''}
<link rel="icon" href="{root}img/icon.png">
<link rel="stylesheet" href="{root}style.css">
</head>
<body>
<header>
<a class="brand" href="{root}{lang}/"><img src="{root}img/icon.png" alt="">Cam Vault</a>
{links}
</header>
<main>
{body}
</main>
<footer>
<a href="mailto:{EMAIL}">{EMAIL}</a>
<a href="{root}{t['other']}/{path}" lang="{L[t['other']]['html']}">{t['other_name']}</a>
</footer>
</body>
</html>
""")


for lang, t in L.items():
    badge = (f'<a class="store" href="{STORE}"><img src="https://toolbox.marketingtools.apple.com/api/v2/badges/download-on-the-app-store/black/{t["badge"]}" '
             f'alt="{t["badge_alt"]}" style="width:180px;height:60px;border-radius:0"></a>') if IN_STORE else ""
    cards = "\n".join(f"<section><h2>{h}</h2><p>{p}</p></section>" for h, p in t["features"])
    page(lang, "", t["title"], t["lead"],
         f'<div class="hero"><img src="../img/icon.png" alt=""><h1>{t["headline"]}</h1><p>{t["lead"]}</p>{badge}</div>\n<div class="features">\n{cards}\n</div>')
    for name in t["nav"]:
        source = (HERE / "textos" / f"{lang}-{name}.md").read_text().replace("{data}", t["date"]).replace("{email}", EMAIL)
        heading = re.match(r"# (.+)", source)[1]
        lead = re.sub(r"\*\*|\[|\]\(.+?\)", "", [b for b in source.split("\n\n") if not b.startswith(("#", "Em vigor", "Effective"))][0])
        page(lang, name, f"{heading} | Cam Vault", lead[:155].rsplit(" ", 1)[0] + "…", f"<article>\n{markdown(source)}\n</article>")

# A raiz escolhe a língua do navegador. Sem JavaScript, mostra os dois links.
(HERE / "index.html").write_text(f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cam Vault</title>
<link rel="icon" href="img/icon.png">
<link rel="stylesheet" href="style.css">
<script>location.replace((navigator.language || "").startsWith("pt") ? "pt/" : "en/")</script>
</head>
<body><header><a class="brand" href="en/"><img src="img/icon.png" alt="">Cam Vault</a><a href="pt/" lang="pt-BR">Português</a><a href="en/">English</a></header></body>
</html>
""")
urls = [f"{BASE}/{lang}/{n + '/' if n else ''}" for lang in L for n in ("", "help", "privacy", "terms")]
(HERE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                  + "\n".join(f"<url><loc>{u}</loc></url>" for u in urls) + "\n</urlset>\n")
print(len(urls), "páginas")
