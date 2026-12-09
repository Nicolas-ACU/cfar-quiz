#!/usr/bin/env python3
"""Veille hebdomadaire des RFE et RPP publiées sur sfar.org.

Lit la liste des fiches des catégories RFE et RPP par l'interface de données
WordPress de la SFAR, la compare au relevé précédent (sfar-fiches.json) et
écrit un compte rendu des nouveautés dans changements.md.
Le script s'arrête en erreur si la SFAR ne répond pas : GitHub prévient alors
par courriel que la veille a échoué, et le relevé précédent est conservé.
"""
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
RELEVE = os.path.join(ICI, "sfar-fiches.json")
TEXTES = os.path.join(ICI, "quiz-textes.json")
JOURNAL = os.path.join(ICI, "journal.md")
COMPTE_RENDU = os.path.join(ICI, "changements.md")
API = "https://sfar.org/wp-json/wp/v2/"
ENTETES = {"User-Agent": "CFAR-veille/1.0 (veille hebdomadaire du CFAR ; contact@cfar.org)"}


def lire(chemin, params):
    """Une requête vers l'API de la SFAR ; renvoie (données, nombre de pages)."""
    if os.environ.get("SFAR_MOCK"):  # pour les essais hors ligne
        maquette = json.load(open(os.environ["SFAR_MOCK"], encoding="utf-8"))
        return maquette[chemin], 1
    url = API + chemin + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=ENTETES)
    with urllib.request.urlopen(req, timeout=30) as rep:
        pages = int(rep.headers.get("X-WP-TotalPages") or 1)
        return json.loads(rep.read().decode("utf-8")), pages


def texte(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h or ""))).strip()


def releve_sfar():
    cats, _ = lire("categories", {"slug": "rfe,rpp", "_fields": "id,slug"})
    ids = {c["slug"]: c["id"] for c in cats}
    if not {"rfe", "rpp"} <= set(ids):
        sys.exit("Les catégories RFE et RPP de la SFAR ont changé : la veille doit être revue.")
    nom = {v: k.upper() for k, v in ids.items()}
    fiches, page, pages = {}, 1, 1
    while page <= pages:
        lot, pages = lire("posts", {
            "categories": f"{ids['rfe']},{ids['rpp']}", "per_page": 100, "page": page,
            "orderby": "id", "order": "asc",
            "_fields": "id,date,modified_gmt,link,title,categories"})
        for f in lot:
            fiches[str(f["id"])] = {
                "titre": texte(f["title"]["rendered"]),
                "lien": f["link"],
                "type": "/".join(sorted(nom[c] for c in f.get("categories", []) if c in nom)),
                "mise_en_ligne": f["date"][:10],
                "modifiee": f.get("modified_gmt", ""),
            }
        page += 1
    if len(fiches) < 50:
        sys.exit(f"Relevé SFAR anormalement court ({len(fiches)} fiches) : conservé tel quel.")
    return fiches


def norm(s):
    s = s.lower()
    for a, b in (("àâä", "a"), ("éèêë", "e"), ("îï", "i"), ("ôö", "o"), ("ùûü", "u"), ("ç", "c")):
        for ch in a:
            s = s.replace(ch, b)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def questions_liees(fiche, textes):
    """Textes du quiz qui pointent vers cette fiche, ou dont le titre lui ressemble."""
    lien = fiche["lien"].rstrip("/")
    mots = set(norm(fiche["titre"]).split()) - {"de", "la", "le", "les", "des", "du", "en", "et", "l", "d", "a", "au", "chez"}
    trouves = []
    for t in textes:
        if t["lien"].rstrip("/") == lien:
            trouves.append(dict(t, lien_quiz="lien identique"))
            continue
        commun = mots & set(norm(t["titre"]).split())
        if len(mots) >= 3 and len(commun) >= max(3, round(len(mots) * 0.8)):
            trouves.append(dict(t, lien_quiz="titre proche"))
    return trouves


def main():
    aujourd = dt.date.today().isoformat()
    nouveau = releve_sfar()
    if not os.path.exists(RELEVE):
        json.dump(nouveau, open(RELEVE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        open(JOURNAL, "a", encoding="utf-8").write(f"- {aujourd} : veille initialisée, {len(nouveau)} fiches RFE/RPP relevées.\n")
        open(COMPTE_RENDU, "w", encoding="utf-8").write(
            f"Veille SFAR initialisée le {aujourd} : {len(nouveau)} fiches RFE et RPP relevées sur sfar.org.\n\n"
            "Les prochains relevés hebdomadaires signaleront ici les fiches nouvelles, modifiées ou retirées.\n")
        print("initialisation")
        return
    ancien = json.load(open(RELEVE, encoding="utf-8"))
    textes = json.load(open(TEXTES, encoding="utf-8"))
    blocs = []
    for i, f in sorted(nouveau.items(), key=lambda x: x[1]["mise_en_ligne"], reverse=True):
        a = ancien.get(i)
        if a is None:
            etat = "Nouvelle fiche"
        elif a["modifiee"] != f["modifiee"] or a["titre"] != f["titre"] or a["lien"] != f["lien"]:
            etat = "Fiche modifiée"
        else:
            continue
        liees = questions_liees(f, textes)
        q = ("\n".join(f"  - Quiz ({t['lien_quiz']}) : **{t['code']}**, {t['questions']} question(s) — {t['titre']}" for t in liees)
             or "  - Aucun texte du quiz ne s'y rapporte : sujet possible de nouvelles questions.")
        blocs.append(f"### {etat} — {f['type'] or 'type ?'}\n**{f['titre']}**  \n"
                     f"Mise en ligne : {f['mise_en_ligne']} · dernière modification : {f['modifiee'][:10]}  \n"
                     f"{f['lien']}\n{q}\n")
    for i, a in ancien.items():
        if i not in nouveau:
            blocs.append(f"### Fiche retirée\n**{a['titre']}**  \n{a['lien']}\n")
    json.dump(nouveau, open(RELEVE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not blocs:
        # Une ligne par semaine : garde le dépôt actif (GitHub suspend les tâches
        # programmées d'un dépôt public sans activité pendant 60 jours).
        open(JOURNAL, "a", encoding="utf-8").write(f"- {aujourd} : aucun changement ({len(nouveau)} fiches).\n")
        print("aucun changement")
        return
    open(JOURNAL, "a", encoding="utf-8").write(f"- {aujourd} : {len(blocs)} changement(s).\n")
    open(COMPTE_RENDU, "w", encoding="utf-8").write(
        f"Relevé du {aujourd} : {len(blocs)} changement(s) dans les RFE et RPP de la SFAR.\n\n"
        + "\n".join(blocs)
        + "\n---\nÀ faire : transmettre les nouveaux textes pour mise à jour du quiz, "
          "et avancer la date de contrôle des questions concernées.\n")
    print(f"{len(blocs)} changement(s)")


if __name__ == "__main__":
    main()
