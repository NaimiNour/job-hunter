"""
Job Hunter — PhD & DevOps | Canada · France · Algérie
Recherche quotidienne ciblée par pays avec sources locales spécialisées
"""

import os
import json
import smtplib
import requests
from datetime import datetime, date
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from bs4 import BeautifulSoup
from pathlib import Path

CONFIG = {
    "phd_sources": [
        {"name": "LinkedIn Canada (PhD)",       "country": "🇨🇦 Canada",  "url": "https://www.linkedin.com/jobs/search/?keywords={query}&location=Canada&f_TPR=r86400&sortBy=DD",          "type": "linkedin"},
        {"name": "LinkedIn France (PhD)",        "country": "🇫🇷 France",  "url": "https://www.linkedin.com/jobs/search/?keywords={query}&location=France&f_TPR=r86400&sortBy=DD",           "type": "linkedin"},
        {"name": "University Affairs (Canada)",  "country": "🇨🇦 Canada",  "url": "https://www.universityaffairs.ca/search-job/?q={query}",                                                   "type": "generic"},
        {"name": "ABG (France)",                 "country": "🇫🇷 France",  "url": "https://www.abg.asso.fr/fr/candidat/emploi.html?q={query}",                                                "type": "generic"},
        {"name": "Emploi CNRS",                  "country": "🇫🇷 France",  "url": "https://emploi.cnrs.fr/Offres/Doctorant/?q={query}",                                                       "type": "generic"},
        {"name": "Indeed France (PhD)",          "country": "🇫🇷 France",  "url": "https://fr.indeed.com/jobs?q={query}&l=France&sort=date&fromage=1",                                        "type": "indeed_fr"},
        {"name": "Academic Positions Canada",    "country": "🇨🇦 Canada",  "url": "https://academicpositions.com/find-jobs/in-canada?q={query}",                                              "type": "generic"},
        {"name": "Job Bank Canada (PhD)",        "country": "🇨🇦 Canada",  "url": "https://www.jobbank.gc.ca/jobsearch/jobsearch?searchterm={query}&sort=D",                                 "type": "generic"},
    ],
    "devops_sources": [
        {"name": "LinkedIn Algérie (DevOps)",    "country": "🇩🇿 Algérie", "url": "https://www.linkedin.com/jobs/search/?keywords={query}&location=Algeria&f_TPR=r86400&sortBy=DD",          "type": "linkedin"},
        {"name": "LinkedIn France (DevOps)",     "country": "🇫🇷 France",  "url": "https://www.linkedin.com/jobs/search/?keywords={query}&location=France&f_TPR=r86400&sortBy=DD",           "type": "linkedin"},
        {"name": "LinkedIn Canada (DevOps)",     "country": "🇨🇦 Canada",  "url": "https://www.linkedin.com/jobs/search/?keywords={query}&location=Canada&f_TPR=r86400&sortBy=DD",           "type": "linkedin"},
        {"name": "Emploitic (Algérie)",          "country": "🇩🇿 Algérie", "url": "https://www.emploitic.com/emploi/recherche?q={query}",                                                    "type": "generic"},
        {"name": "Rekrute (Algérie)",            "country": "🇩🇿 Algérie", "url": "https://www.rekrute.com/offres-emploi.html?s={query}&p=1&o=1",                                            "type": "generic"},
        {"name": "Bayt.com (Algérie)",           "country": "🇩🇿 Algérie", "url": "https://www.bayt.com/fr/algerie/jobs/{query}-jobs/",                                                      "type": "generic"},
        {"name": "France Travail",               "country": "🇫🇷 France",  "url": "https://candidat.francetravail.fr/offres/recherche?motsCles={query}&tri=1",                               "type": "generic"},
        {"name": "Indeed France (DevOps)",       "country": "🇫🇷 France",  "url": "https://fr.indeed.com/jobs?q={query}&l=France&sort=date&fromage=1",                                       "type": "indeed_fr"},
        {"name": "Job Bank Canada (DevOps)",     "country": "🇨🇦 Canada",  "url": "https://www.jobbank.gc.ca/jobsearch/jobsearch?searchterm={query}&sort=D",                                 "type": "generic"},
    ],
    "keywords": {
        # ── PhD : Sécurité réseau · IoT · Quantum ─────────────────────────
        "phd": [
            # Sécurité réseau
            "PhD network security",
            "PhD cybersecurity",
            "doctorat sécurité réseau",
            "PhD intrusion detection systems",
            "PhD zero trust security",
            # IoT
            "PhD IoT security",
            "PhD Internet of Things",
            "PhD embedded systems security",
            "PhD edge computing security",
            "doctorat IoT",
            # Quantum
            "PhD quantum cryptography",
            "PhD quantum networking",
            "PhD post-quantum cryptography",
            "PhD quantum communication",
            "doctorat informatique quantique",
        ],
        # ── DevOps/Cloud : niveau intermédiaire ───────────────────────────
        "devops": [
            "DevOps engineer",
            "ingénieur DevOps",
            "Cloud engineer AWS",
            "Cloud engineer Azure",
            "ingénieur cloud",
            "Kubernetes engineer",
            "Platform engineer",
            "CI/CD engineer",
            "Site Reliability Engineer",
            "ingénieur infrastructure cloud",
        ],
    },
    "email": {
        "sender":    os.environ.get("EMAIL_SENDER", ""),
        "password":  os.environ.get("EMAIL_PASSWORD", ""),
        "recipient": os.environ.get("EMAIL_RECIPIENT", ""),
    },
    "output_dir": Path("reports"),
}

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"}


def scrape_linkedin(url, category, country):
    jobs = []
    try:
        soup = BeautifulSoup(requests.get(url, headers=HEADERS, timeout=15).text, "html.parser")
        for card in soup.select("div.base-card")[:8]:
            t = card.select_one("h3.base-search-card__title")
            c = card.select_one("h4.base-search-card__subtitle")
            l = card.select_one("span.job-search-card__location")
            a = card.select_one("a.base-card__full-link")
            if t and a:
                jobs.append({"title": t.get_text(strip=True), "company": c.get_text(strip=True) if c else "N/A",
                             "location": l.get_text(strip=True) if l else country, "link": a["href"].split("?")[0],
                             "source": "LinkedIn", "country": country, "category": category, "date": str(date.today())})
    except Exception as e:
        print(f"    [LinkedIn/{country}] {e}")
    return jobs


def scrape_indeed_fr(url, category, country):
    jobs = []
    try:
        soup = BeautifulSoup(requests.get(url, headers=HEADERS, timeout=15).text, "html.parser")
        for card in soup.select("div.job_seen_beacon")[:8]:
            t = card.select_one("h2.jobTitle span")
            c = card.select_one("span.companyName")
            l = card.select_one("div.companyLocation")
            a = card.select_one("a[id^='job_']")
            if t and a:
                jobs.append({"title": t.get_text(strip=True), "company": c.get_text(strip=True) if c else "N/A",
                             "location": l.get_text(strip=True) if l else country, "link": "https://fr.indeed.com" + a["href"],
                             "source": "Indeed", "country": country, "category": category, "date": str(date.today())})
    except Exception as e:
        print(f"    [Indeed/{country}] {e}")
    return jobs


def scrape_generic(url, source_name, category, country):
    jobs, seen = [], set()
    kw_url = ["job", "offre", "emploi", "poste", "phd", "doctoral", "career", "vacance"]
    try:
        soup = BeautifulSoup(requests.get(url, headers=HEADERS, timeout=15).text, "html.parser")
        for a in soup.select("a[href]"):
            href, text = a["href"], a.get_text(strip=True)
            if len(text) > 20 and href not in seen and not href.startswith("#") and any(k in href.lower() for k in kw_url):
                seen.add(href)
                full = href if href.startswith("http") else "/".join(url.split("/")[:3]) + ("" if href.startswith("/") else "/") + href
                jobs.append({"title": text[:120], "company": "Voir l'offre", "location": country, "link": full,
                             "source": source_name, "country": country, "category": category, "date": str(date.today())})
                if len(jobs) >= 6:
                    break
    except Exception as e:
        print(f"    [{source_name}] {e}")
    return jobs


def collect_jobs():
    all_jobs = []

    # Rotation quotidienne : 1 mot-clé par thème PhD (sécurité, IoT, quantum)
    day_index = date.today().toordinal()
    phd_kws = CONFIG["keywords"]["phd"]
    # Sélectionner 1 mot-clé de chaque thème (indices 0-4 sécurité, 5-9 IoT, 10-14 quantum)
    selected_phd = [
        phd_kws[day_index % 5],           # sécurité réseau
        phd_kws[5 + (day_index % 5)],     # IoT
        phd_kws[10 + (day_index % 5)],    # quantum
    ]

    print("\n🎓 PhD — Canada & France (Sécurité · IoT · Quantum)")
    for src in CONFIG["phd_sources"]:
        for kw in selected_phd:
            url = src["url"].replace("{query}", kw.replace(" ", "%20"))
            print(f"  ↳ {src['country']}  {src['name']}  «{kw}»")
            if src["type"] == "linkedin":    all_jobs += scrape_linkedin(url, "phd", src["country"])
            elif src["type"] == "indeed_fr": all_jobs += scrape_indeed_fr(url, "phd", src["country"])
            else:                            all_jobs += scrape_generic(url, src["name"], "phd", src["country"])

    # DevOps : 3 mots-clés en rotation pour varier les résultats
    dev_kws = CONFIG["keywords"]["devops"]
    selected_dev = [dev_kws[day_index % len(dev_kws)],
                    dev_kws[(day_index + 3) % len(dev_kws)],
                    dev_kws[(day_index + 6) % len(dev_kws)]]

    print("\n⚙️  DevOps/Cloud — Algérie, France & Canada")
    for src in CONFIG["devops_sources"]:
        for kw in selected_dev:
            url = src["url"].replace("{query}", kw.replace(" ", "%20"))
            print(f"  ↳ {src['country']}  {src['name']}  «{kw}»")
            if src["type"] == "linkedin":    all_jobs += scrape_linkedin(url, "devops", src["country"])
            elif src["type"] == "indeed_fr": all_jobs += scrape_indeed_fr(url, "devops", src["country"])
            else:                            all_jobs += scrape_generic(url, src["name"], "devops", src["country"])

    seen, unique = set(), []
    for j in all_jobs:
        if j["link"] not in seen:
            seen.add(j["link"])
            unique.append(j)
    print(f"\n✅ {len(unique)} offres uniques trouvées.")
    return unique


def _cards(job_list):
    if not job_list:
        return "<p style='color:#888;padding:1rem 0'>Aucune offre trouvée aujourd'hui.</p>"
    html = ""
    for j in job_list:
        html += f"""<div class="card">
          <div class="card-top">
            <span class="badge-c">{j['country']}</span>
            <span class="badge-s">{j['source']}</span>
            <span class="dt">{j['date']}</span>
          </div>
          <h3><a href="{j['link']}" target="_blank">{j['title']}</a></h3>
          <p class="meta">🏢 {j['company']} · 📍 {j['location']}</p>
          <a href="{j['link']}" class="btn" target="_blank">Postuler →</a>
        </div>"""
    return html


def generate_html(jobs):
    phd = [j for j in jobs if j["category"] == "phd"]
    dev = [j for j in jobs if j["category"] == "devops"]
    countries = ["🇨🇦 Canada", "🇫🇷 France", "🇩🇿 Algérie"]
    rows = "".join(
        f"<tr><td>{c}</td><td>{sum(1 for j in phd if j['country']==c)}</td>"
        f"<td>{sum(1 for j in dev if j['country']==c)}</td>"
        f"<td>{sum(1 for j in jobs if j['country']==c)}</td></tr>"
        for c in countries if any(j['country']==c for j in jobs)
    )
    return f"""<!DOCTYPE html><html lang="fr"><head><meta charset="UTF-8">
<title>Job Hunter — {date.today()}</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:'Segoe UI',sans-serif;background:#0d1117;color:#e0e0e0;padding:2rem}}
header{{text-align:center;margin-bottom:2rem}}
h1{{font-size:2rem;background:linear-gradient(135deg,#6ee7f7,#a78bfa);-webkit-background-clip:text;-webkit-text-fill-color:transparent}}
header p{{color:#666;margin-top:.3rem}}
table.st{{margin:1.2rem auto;border-collapse:collapse}}
table.st th,table.st td{{padding:.45rem 1.4rem;text-align:center;border:1px solid #21262d;font-size:.88rem}}
table.st th{{background:#161b22;color:#8b949e}}
table.st td:first-child{{text-align:left}}
h2{{font-size:1.2rem;margin:2.2rem 0 .8rem;padding-left:.7rem;border-left:4px solid #a78bfa}}
h2.dv{{border-color:#6ee7f7}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:.8rem}}
.card{{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:1rem;transition:border-color .2s}}
.card:hover{{border-color:#a78bfa}}
.card-top{{display:flex;flex-wrap:wrap;align-items:center;gap:.4rem;margin-bottom:.5rem}}
.badge-c{{font-size:.76rem;background:#21262d;color:#e0e0e0;padding:.18rem .55rem;border-radius:20px}}
.badge-s{{font-size:.73rem;background:#2a1f4a;color:#a78bfa;padding:.18rem .55rem;border-radius:20px}}
.dt{{font-size:.7rem;color:#444;margin-left:auto}}
.card h3{{font-size:.92rem;margin-bottom:.35rem}}
.card h3 a{{color:#e0e0e0;text-decoration:none}}
.card h3 a:hover{{color:#6ee7f7}}
.meta{{color:#666;font-size:.8rem;margin-bottom:.8rem}}
.btn{{display:inline-block;background:linear-gradient(135deg,#6ee7f7,#a78bfa);color:#0d1117;padding:.3rem .85rem;border-radius:7px;font-size:.8rem;font-weight:600;text-decoration:none}}
footer{{text-align:center;margin-top:2.5rem;color:#333;font-size:.75rem}}
</style></head><body>
<header>
  <h1>🎯 Job Hunter</h1>
  <p>Rapport du {datetime.now().strftime('%d/%m/%Y à %H:%M')} — 🇨🇦 Canada · 🇫🇷 France · 🇩🇿 Algérie</p>
  <table class="st">
    <tr><th>Pays</th><th>PhD</th><th>DevOps</th><th>Total</th></tr>
    {rows}
    <tr style="font-weight:600"><td>Total</td><td>{len(phd)}</td><td>{len(dev)}</td><td>{len(jobs)}</td></tr>
  </table>
</header>
<h2>🎓 PhD / Doctorat — Canada & France</h2>
<div class="grid">{_cards(phd)}</div>
<h2 class="dv">⚙️ DevOps / SRE / Cloud — Algérie · France · Canada</h2>
<div class="grid">{_cards(dev)}</div>
<footer>Généré par Job Hunter · {date.today()}</footer>
</body></html>"""


def save_report(jobs):
    CONFIG["output_dir"].mkdir(exist_ok=True)
    today = str(date.today())
    with open(CONFIG["output_dir"] / f"jobs_{today}.json", "w", encoding="utf-8") as f:
        json.dump(jobs, f, ensure_ascii=False, indent=2)
    html_path = CONFIG["output_dir"] / f"jobs_{today}.html"
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(generate_html(jobs))
    print(f"📄 Rapport : {html_path}")
    return html_path


def send_email(jobs):
    cfg = CONFIG["email"]
    if not all([cfg["sender"], cfg["password"], cfg["recipient"]]):
        print("⚠️  Variables EMAIL non configurées — email ignoré.")
        return
    phd = sum(1 for j in jobs if j["category"] == "phd")
    dev = sum(1 for j in jobs if j["category"] == "devops")
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"🎯 Job Hunter — {phd} PhD · {dev} DevOps — {date.today()}"
    msg["From"] = cfg["sender"]
    msg["To"] = cfg["recipient"]
    msg.attach(MIMEText(generate_html(jobs), "html"))
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
            s.login(cfg["sender"], cfg["password"])
            s.sendmail(cfg["sender"], cfg["recipient"], msg.as_string())
        print(f"✉️  Email envoyé à {cfg['recipient']}")
    except Exception as e:
        print(f"❌ Email : {e}")


if __name__ == "__main__":
    print("=" * 58)
    print("  🎯 JOB HUNTER — PhD & DevOps")
    print("  🌍 Canada · France · Algérie")
    print(f"  📅 {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    print("=" * 58)
    jobs = collect_jobs()
    save_report(jobs)
    send_email(jobs)
    print("\n✅ Terminé !")
