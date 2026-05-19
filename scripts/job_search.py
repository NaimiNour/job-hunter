"""
Job Hunter - Recherche automatique d'offres PhD & DevOps
Scrape LinkedIn, Indeed, EuroScienceJobs, FindAPhD et génère rapport HTML + email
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

# ─── Configuration ────────────────────────────────────────────────────────────
CONFIG = {
    "keywords": {
        "phd": ["PhD position", "PhD fellowship", "Doctoral researcher", "Doctorat", "PhD studentship"],
        "devops": ["DevOps engineer", "Site Reliability Engineer", "SRE", "Platform engineer", "Cloud engineer"],
    },
    "sources": [
        {
            "name": "LinkedIn",
            "url": "https://www.linkedin.com/jobs/search/?keywords={query}&f_TPR=r86400&sortBy=DD",
            "type": "linkedin",
        },
        {
            "name": "Indeed",
            "url": "https://www.indeed.com/jobs?q={query}&sort=date&fromage=1",
            "type": "indeed",
        },
        {
            "name": "EuroScienceJobs (PhD)",
            "url": "https://eurosciencejobs.com/job_search/result/?q={query}&date_posted=1",
            "type": "generic",
            "phd_only": True,
        },
        {
            "name": "FindAPhD",
            "url": "https://www.findaphd.com/phds/?Keywords={query}",
            "type": "findaphd",
            "phd_only": True,
        },
        {
            "name": "We Work Remotely (DevOps)",
            "url": "https://weworkremotely.com/remote-jobs/search?term={query}",
            "type": "generic",
            "devops_only": True,
        },
    ],
    "email": {
        "sender": os.environ.get("EMAIL_SENDER", ""),
        "password": os.environ.get("EMAIL_PASSWORD", ""),
        "recipient": os.environ.get("EMAIL_RECIPIENT", ""),
    },
    "output_dir": Path("reports"),
}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

# ─── Scrapers ──────────────────────────────────────────────────────────────────

def scrape_linkedin(url: str, category: str) -> list[dict]:
    """Scrape LinkedIn jobs (public listing)."""
    jobs = []
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        soup = BeautifulSoup(resp.text, "html.parser")
        cards = soup.select("div.base-card")[:10]
        for card in cards:
            title_el = card.select_one("h3.base-search-card__title")
            company_el = card.select_one("h4.base-search-card__subtitle")
            location_el = card.select_one("span.job-search-card__location")
            link_el = card.select_one("a.base-card__full-link")
            if title_el and link_el:
                jobs.append({
                    "title": title_el.get_text(strip=True),
                    "company": company_el.get_text(strip=True) if company_el else "N/A",
                    "location": location_el.get_text(strip=True) if location_el else "International",
                    "link": link_el["href"].split("?")[0],
                    "source": "LinkedIn",
                    "category": category,
                    "date": str(date.today()),
                })
    except Exception as e:
        print(f"  [LinkedIn] Erreur: {e}")
    return jobs


def scrape_indeed(url: str, category: str) -> list[dict]:
    """Scrape Indeed jobs."""
    jobs = []
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        soup = BeautifulSoup(resp.text, "html.parser")
        cards = soup.select("div.job_seen_beacon")[:10]
        for card in cards:
            title_el = card.select_one("h2.jobTitle span")
            company_el = card.select_one("span.companyName")
            location_el = card.select_one("div.companyLocation")
            link_el = card.select_one("a[id^='job_']")
            if title_el and link_el:
                jobs.append({
                    "title": title_el.get_text(strip=True),
                    "company": company_el.get_text(strip=True) if company_el else "N/A",
                    "location": location_el.get_text(strip=True) if location_el else "International",
                    "link": "https://www.indeed.com" + link_el["href"],
                    "source": "Indeed",
                    "category": category,
                    "date": str(date.today()),
                })
    except Exception as e:
        print(f"  [Indeed] Erreur: {e}")
    return jobs


def scrape_findaphd(url: str) -> list[dict]:
    """Scrape FindAPhD."""
    jobs = []
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        soup = BeautifulSoup(resp.text, "html.parser")
        cards = soup.select("div.phd-result__details")[:10]
        for card in cards:
            title_el = card.select_one("h3 a")
            uni_el = card.select_one("div.phd-result__key-info h4")
            if title_el:
                jobs.append({
                    "title": title_el.get_text(strip=True),
                    "company": uni_el.get_text(strip=True) if uni_el else "Université",
                    "location": "International",
                    "link": "https://www.findaphd.com" + title_el["href"],
                    "source": "FindAPhD",
                    "category": "phd",
                    "date": str(date.today()),
                })
    except Exception as e:
        print(f"  [FindAPhD] Erreur: {e}")
    return jobs


def scrape_generic(url: str, source_name: str, category: str) -> list[dict]:
    """Scrape générique — récupère tous les liens d'offres."""
    jobs = []
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        soup = BeautifulSoup(resp.text, "html.parser")
        links = soup.select("a[href]")
        seen = set()
        for a in links:
            href = a["href"]
            text = a.get_text(strip=True)
            if (
                len(text) > 15
                and href not in seen
                and not href.startswith("#")
                and "job" in href.lower()
            ):
                seen.add(href)
                full_url = href if href.startswith("http") else url.split("/")[0] + "//" + url.split("/")[2] + href
                jobs.append({
                    "title": text[:120],
                    "company": "Voir l'offre",
                    "location": "International",
                    "link": full_url,
                    "source": source_name,
                    "category": category,
                    "date": str(date.today()),
                })
                if len(jobs) >= 8:
                    break
    except Exception as e:
        print(f"  [{source_name}] Erreur: {e}")
    return jobs


# ─── Orchestration ─────────────────────────────────────────────────────────────

def collect_jobs() -> list[dict]:
    all_jobs = []

    print("\n🔍 Recherche PhD en cours...")
    for kw in CONFIG["keywords"]["phd"][:2]:
        for src in CONFIG["sources"]:
            if src.get("devops_only"):
                continue
            url = src["url"].replace("{query}", kw.replace(" ", "%20"))
            print(f"  ↳ {src['name']} — '{kw}'")
            if src["type"] == "linkedin":
                all_jobs += scrape_linkedin(url, "phd")
            elif src["type"] == "indeed":
                all_jobs += scrape_indeed(url, "phd")
            elif src["type"] == "findaphd":
                all_jobs += scrape_findaphd(url)
            else:
                all_jobs += scrape_generic(url, src["name"], "phd")

    print("\n⚙️  Recherche DevOps en cours...")
    for kw in CONFIG["keywords"]["devops"][:2]:
        for src in CONFIG["sources"]:
            if src.get("phd_only"):
                continue
            url = src["url"].replace("{query}", kw.replace(" ", "%20"))
            print(f"  ↳ {src['name']} — '{kw}'")
            if src["type"] == "linkedin":
                all_jobs += scrape_linkedin(url, "devops")
            elif src["type"] == "indeed":
                all_jobs += scrape_indeed(url, "devops")
            else:
                all_jobs += scrape_generic(url, src["name"], "devops")

    # Dédupliquer par lien
    seen_links = set()
    unique = []
    for j in all_jobs:
        if j["link"] not in seen_links:
            seen_links.add(j["link"])
            unique.append(j)

    print(f"\n✅ {len(unique)} offres uniques trouvées.")
    return unique


# ─── Rapport HTML ──────────────────────────────────────────────────────────────

def generate_html(jobs: list[dict]) -> str:
    phd_jobs = [j for j in jobs if j["category"] == "phd"]
    devops_jobs = [j for j in jobs if j["category"] == "devops"]

    def job_cards(job_list):
        if not job_list:
            return "<p style='color:#888;'>Aucune offre trouvée aujourd'hui.</p>"
        html = ""
        for j in job_list:
            html += f"""
            <div class="card">
              <div class="card-header">
                <span class="source">{j['source']}</span>
                <span class="date">{j['date']}</span>
              </div>
              <h3><a href="{j['link']}" target="_blank">{j['title']}</a></h3>
              <p class="meta">🏢 {j['company']} &nbsp;|&nbsp; 📍 {j['location']}</p>
              <a href="{j['link']}" class="btn" target="_blank">Voir l'offre →</a>
            </div>"""
        return html

    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Job Hunter — {date.today()}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Segoe UI', sans-serif; background: #0f1117; color: #e0e0e0; padding: 2rem; }}
  header {{ text-align: center; margin-bottom: 3rem; }}
  header h1 {{ font-size: 2.2rem; background: linear-gradient(135deg, #6ee7f7, #a78bfa); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }}
  header p {{ color: #888; margin-top: .5rem; }}
  .stats {{ display: flex; justify-content: center; gap: 2rem; margin: 1.5rem 0; }}
  .stat {{ background: #1a1d27; border-radius: 12px; padding: 1rem 2rem; text-align: center; }}
  .stat .num {{ font-size: 2rem; font-weight: 700; color: #a78bfa; }}
  .stat .label {{ color: #888; font-size: .85rem; }}
  h2 {{ font-size: 1.4rem; margin: 2.5rem 0 1rem; padding-left: .5rem;
        border-left: 4px solid #a78bfa; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 1rem; }}
  .card {{ background: #1a1d27; border: 1px solid #2a2d3a; border-radius: 12px; padding: 1.2rem;
           transition: border-color .2s; }}
  .card:hover {{ border-color: #a78bfa; }}
  .card-header {{ display: flex; justify-content: space-between; margin-bottom: .6rem; }}
  .source {{ background: #2a2d3a; color: #a78bfa; font-size: .75rem; padding: .2rem .6rem; border-radius: 20px; }}
  .date {{ color: #555; font-size: .75rem; }}
  .card h3 {{ font-size: 1rem; margin-bottom: .5rem; }}
  .card h3 a {{ color: #e0e0e0; text-decoration: none; }}
  .card h3 a:hover {{ color: #6ee7f7; }}
  .meta {{ color: #888; font-size: .83rem; margin-bottom: 1rem; }}
  .btn {{ display: inline-block; background: linear-gradient(135deg, #6ee7f7, #a78bfa);
          color: #0f1117; padding: .4rem 1rem; border-radius: 8px; font-size: .85rem;
          font-weight: 600; text-decoration: none; }}
  .btn:hover {{ opacity: .85; }}
  footer {{ text-align: center; margin-top: 3rem; color: #444; font-size: .8rem; }}
</style>
</head>
<body>
<header>
  <h1>🎯 Job Hunter</h1>
  <p>Rapport du {datetime.now().strftime('%d/%m/%Y à %H:%M')}</p>
  <div class="stats">
    <div class="stat"><div class="num">{len(phd_jobs)}</div><div class="label">Offres PhD</div></div>
    <div class="stat"><div class="num">{len(devops_jobs)}</div><div class="label">Offres DevOps</div></div>
    <div class="stat"><div class="num">{len(jobs)}</div><div class="label">Total</div></div>
  </div>
</header>

<h2>🎓 Postes PhD / Doctorat</h2>
<div class="grid">{job_cards(phd_jobs)}</div>

<h2>⚙️ Postes DevOps / SRE / Cloud</h2>
<div class="grid">{job_cards(devops_jobs)}</div>

<footer>Généré automatiquement par Job Hunter · {date.today()}</footer>
</body>
</html>"""


# ─── Sauvegarde & Email ────────────────────────────────────────────────────────

def save_report(jobs: list[dict]) -> Path:
    CONFIG["output_dir"].mkdir(exist_ok=True)
    today = str(date.today())

    # JSON
    json_path = CONFIG["output_dir"] / f"jobs_{today}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(jobs, f, ensure_ascii=False, indent=2)

    # HTML
    html_path = CONFIG["output_dir"] / f"jobs_{today}.html"
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(generate_html(jobs))

    print(f"📄 Rapport sauvegardé : {html_path}")
    return html_path


def send_email(jobs: list[dict], html_path: Path):
    cfg = CONFIG["email"]
    if not all([cfg["sender"], cfg["password"], cfg["recipient"]]):
        print("⚠️  Variables EMAIL non configurées — email ignoré.")
        return

    phd_count = sum(1 for j in jobs if j["category"] == "phd")
    devops_count = sum(1 for j in jobs if j["category"] == "devops")

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"🎯 Job Hunter — {phd_count} PhD + {devops_count} DevOps — {date.today()}"
    msg["From"] = cfg["sender"]
    msg["To"] = cfg["recipient"]

    html_content = generate_html(jobs)
    msg.attach(MIMEText(html_content, "html"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(cfg["sender"], cfg["password"])
            server.sendmail(cfg["sender"], cfg["recipient"], msg.as_string())
        print(f"✉️  Email envoyé à {cfg['recipient']}")
    except Exception as e:
        print(f"❌ Erreur email : {e}")


# ─── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 55)
    print("  🎯 JOB HUNTER — PhD & DevOps — International")
    print(f"  📅 {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    print("=" * 55)

    jobs = collect_jobs()
    html_path = save_report(jobs)
    send_email(jobs, html_path)

    print("\n✅ Terminé !")
