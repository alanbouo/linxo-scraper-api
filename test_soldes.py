"""Test de l'analyse du texte de la page des comptes (mise en page d'apres les captures du 03/12/2026)."""
import sys, types
# main.py importe Playwright, FastAPI, etc. : on n'extrait que la fonction pure.
import re, ast, textwrap, unicodedata

src = open("main.py").read()
tree = ast.parse(src)
noms = {"SECTIONS_SOLDES", "SECTIONS_PARENTES", "RE_MONTANT"}
morceaux = []
for n in tree.body:
    if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) in noms:
        morceaux.append(ast.get_source_segment(src, n))
    if isinstance(n, ast.FunctionDef) and n.name in ("_sans_accent", "_montant", "analyser_soldes"):
        morceaux.append(ast.get_source_segment(src, n))
ns = {"re": re, "unicodedata": unicodedata}
exec("\n\n".join(morceaux), ns)
analyser = ns["analyser_soldes"]

TEXTE = """Epargne
45 342,39 €
Epargne liquide
17 670,19 €
Livret A (x0934)
Crédit Agricole - Anjou-Maine
902,41 €
Livret A (x4832)
Crédit Agricole - Anjou-Maine
14 879,45 €
Epargne Retraite et Salariale
6 939,61 €
PER OBLIGATOIRE ENEDIS
Natixis Interépargne
2 011,57 €
Crédits
210 012,61 €
Prêt Tout Habitat (x97...)
Crédit Agricole - Anjou-Maine
126 456,88 €
Ajouter un compte
"""

TEXTE_REPLIE = """Mes comptes
300,00 €
Epargne
290,00 €
Epargne liquide
100,00 €
Livret A (x1)
Crédit Agricole
100,00 €
Epargne financière
190,00 €
Courants
10,00 €
Compte (x2)
Banque
10,00 €
Ajouter un compte
15.04.26
Compte (x2)
Banque
-5,00 €
"""


def test_section_repliee_et_arret_au_bouton():
    c = analyser(TEXTE_REPLIE)
    assert [(x["compte"], x["solde"]) for x in c] == [
        ("Livret A (x1)", 100.0), ("Compte (x2)", 10.0), ("Epargne financière", 190.0)]
    assert c[-1]["synthetique"] is True


def test_analyse():
    c = [x for x in analyser(TEXTE) if not x.get("synthetique")]
    assert [(x["compte"], x["solde"], x["section"]) for x in c] == [
        ("Livret A (x0934)", 902.41, "Epargne liquide"),
        ("Livret A (x4832)", 14879.45, "Epargne liquide"),
        ("PER OBLIGATOIRE ENEDIS", 2011.57, "Epargne Retraite et Salariale"),
        ("Prêt Tout Habitat (x97...)", 126456.88, "Crédits"),
    ]

if __name__ == "__main__":
    test_analyse(); test_section_repliee_et_arret_au_bouton(); print("ok")
