# ===================================================================
#  « Réussir mon UE » : application web (Streamlit)
#  Palette : bleu nuit #0B2545, bleu royal #1E63D6, bleu ciel #EAF2FF, blanc
#  Couleurs secondaires : turquoise #00B4D8, vert #2BB673, orange #FF9F1C, rouge #E5484D
# ===================================================================

# Charge joblib : l'outil qui relit le modèle enregistré dans le fichier .joblib
import joblib
# Charge pandas : sert à fabriquer des petits tableaux (la ligne à prédire, le tableau « et si ? »)
import pandas as pd
# Charge streamlit : la bibliothèque qui transforme ce fichier Python en page web
import streamlit as st

# Réglages de la page (doit être la TOUTE PREMIÈRE commande Streamlit) :
# titre de l'onglet du navigateur, petite icône, mise en page centrée (agréable sur téléphone)
st.set_page_config(page_title="Réussir mon UE", page_icon="🎓", layout="centered")

# ------------------------------------------------------------------
# 1. DONNÉES FIXES
# ------------------------------------------------------------------

# Dictionnaire « code de l'UE : intitulé », d'après les PV de notes
INTITULES = {
    "INF315": "Conception et analyse des algorithmes",
    "INF325": "Langages formels et compilation",
    "INF335": "Probabilité et statistique",
    "INF345": "Génie logiciel",
    "INF355": "Ingénierie des applications web et mobile",
    "INF365": "Ingénierie de données",
}

# Conseils généraux selon le type de matière (à adapter au contenu réel du cours)
CONSEILS_UE = {
    "INF315": [
        "Déroule les algorithmes à la main sur de petits exemples avant de chercher à les retenir.",
        "Entraîne-toi à calculer et à justifier la complexité (O(...)) de chaque algorithme.",
        "Apprends à reconnaître la bonne stratégie selon l'énoncé (diviser pour régner, glouton, programmation dynamique...).",
    ],
    "INF325": [
        "Fais beaucoup d'exercices de construction d'automates et de grammaires : c'est un savoir-faire, pas de la mémoire.",
        "Refais à la main les conversions et les dérivations vues en TD, sans regarder la correction.",
        "Écris sur une feuille les définitions et les théorèmes clés, puis récite-les sans le cours.",
    ],
    "INF335": [
        "Résume toutes les formules du cours sur une seule page, puis refais-la de mémoire.",
        "Pose toujours les événements ou les variables avant de calculer.",
        "Vérifie que tes résultats sont plausibles (une probabilité est toujours entre 0 et 1).",
    ],
    "INF345": [
        "Entraîne-toi à dessiner des diagrammes (cas d'utilisation, classes, séquence) à partir d'un énoncé.",
        "Relie chaque notion (cycle de vie, méthodes, tests) à un exemple concret de projet.",
        "Maîtrise le vocabulaire précis : il rapporte des points faciles en théorie.",
    ],
    "INF355": [
        "Pratique : construis une petite application de bout en bout plutôt que de seulement relire le cours.",
        "Sois capable d'expliquer l'architecture (client, serveur, API, base de données) avec un schéma.",
        "Refais les TP en repartant d'un projet vide, pour vérifier que tu sais tout faire seul.",
    ],
    "INF365": [
        "Entraîne-toi à modéliser des données à partir d'un énoncé et à écrire des requêtes.",
        "Comprends les étapes de la préparation des données : collecte, nettoyage, transformation, contrôle.",
        "Prends un jeu de données simple et refais toutes les étapes toi-même, comme dans un vrai projet.",
    ],
}

# ------------------------------------------------------------------
# 2. STYLE (CSS) : couleurs, cartes, barres
# ------------------------------------------------------------------

# st.markdown(..., unsafe_allow_html=True) permet d'écrire du HTML et du CSS.
# Les lignes entre /* et */ sont des commentaires CSS.
st.markdown(
    """
<style>
/* Fond général et largeur de la page */
.stApp { background: #F4F8FF; }
.block-container { padding-top: 1.4rem; max-width: 820px; }
/* On masque le menu et le pied de page par défaut de Streamlit */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
/* Bandeau d'en-tête : dégradé du bleu nuit au turquoise */
.hero { background: linear-gradient(135deg, #0B2545 0%, #1E63D6 62%, #00B4D8 100%); color: #FFFFFF; padding: 1.6rem 1.5rem; border-radius: 20px; box-shadow: 0 10px 28px rgba(30,99,214,0.28); margin-bottom: 1.2rem; }
.hero h1 { color: #FFFFFF !important; margin: 0.5rem 0 0.3rem 0; padding: 0; font-size: 2.1rem; }
.hero p { color: #EAF2FF !important; margin: 0; font-size: 1.03rem; }
.badge { display: inline-block; background: rgba(255,255,255,0.18); color: #FFFFFF; border: 1px solid rgba(255,255,255,0.4); border-radius: 999px; padding: 0.15rem 0.85rem; font-size: 0.8rem; }
/* Formulaire : carte blanche */
[data-testid="stForm"] { background: #FFFFFF; border: 1px solid #D6E4FF; border-radius: 18px; padding: 1.2rem 1.2rem 0.6rem 1.2rem; box-shadow: 0 4px 14px rgba(11,37,69,0.06); }
/* Bouton principal : dégradé bleu, pleine largeur */
[data-testid="stFormSubmitButton"] button, .stButton button { background: linear-gradient(135deg, #1E63D6, #00B4D8); color: #FFFFFF; border: none; border-radius: 12px; padding: 0.6rem 1.2rem; font-weight: 700; width: 100%; }
[data-testid="stFormSubmitButton"] button:hover, .stButton button:hover { filter: brightness(1.08); color: #FFFFFF; }
/* Cartes blanches de résultats */
.carte { background: #FFFFFF; border: 1px solid #D6E4FF; border-radius: 16px; padding: 1.1rem 1.2rem; box-shadow: 0 4px 14px rgba(11,37,69,0.06); margin-bottom: 0.9rem; color: #0B2545; }
.titre-carte { color: #5B6B84; font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.3rem; }
.gros-chiffre { font-size: 2.8rem; font-weight: 800; line-height: 1.1; }
.valeur { font-size: 1.55rem; font-weight: 800; color: #0B2545; line-height: 1.2; }
.sous-texte { color: #5B6B84; font-size: 0.82rem; margin-top: 0.25rem; }
/* Barre de progression de la probabilité */
.barre { background: #E3ECFB; border-radius: 999px; height: 14px; overflow: hidden; margin: 0.6rem 0 0.8rem 0; }
.barre-remplie { height: 100%; border-radius: 999px; }
.etiquette { display: inline-block; color: #FFFFFF; border-radius: 999px; padding: 0.15rem 0.9rem; font-size: 0.85rem; font-weight: 700; }
/* Échelle de 0 à 20 avec repères */
.piste { position: relative; height: 12px; border-radius: 999px; background: linear-gradient(90deg, #E5484D 0%, #FF9F1C 40%, #2BB673 100%); margin: 2.6rem 0.8rem 2.8rem 0.8rem; }
.repere { position: absolute; top: -7px; width: 4px; height: 26px; background: #0B2545; border-radius: 2px; }
.repere span { position: absolute; white-space: nowrap; transform: translateX(-50%); font-size: 0.76rem; font-weight: 700; color: #0B2545; }
.repere.haut span { bottom: 32px; }
.repere.bas span { top: 32px; }
/* Encarts de conseils : bande de couleur à gauche */
.encart { border-left: 6px solid #1E63D6; background: #FFFFFF; border-radius: 12px; padding: 0.9rem 1.1rem; margin: 0.6rem 0; box-shadow: 0 3px 10px rgba(11,37,69,0.05); color: #0B2545; }
.encart.turquoise { border-left-color: #00B4D8; }
.encart.vert { border-left-color: #2BB673; }
.encart.orange { border-left-color: #FF9F1C; }
.encart.rouge { border-left-color: #E5484D; }
/* Onglets : texte en gras */
.stTabs [data-baseweb="tab"] p { font-weight: 700; }
</style>
""",
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# 3. PETITES FONCTIONS UTILES
# ------------------------------------------------------------------

# « def » définit une fonction : un bloc de code réutilisable, qui reçoit des valeurs et renvoie un résultat
def fr(nombre, decimales=1):
    # Écrit un nombre à la française, avec une virgule : 8.9 devient "8,9"
    # f"{nombre:.{decimales}f}" arrondit le nombre au bon nombre de décimales
    return f"{nombre:.{decimales}f}".replace(".", ",")


def encart(texte, couleur=""):
    # Renvoie le HTML d'un encart de conseil ; "couleur" ajoute une classe CSS (turquoise, vert, orange, rouge)
    return f"<div class='encart {couleur}'>{texte}</div>"


def carte_valeur(titre, valeur, sous_texte):
    # Renvoie le HTML d'une petite carte : un titre, une grosse valeur, une ligne d'explication
    return (f"<div class='carte'><div class='titre-carte'>{titre}</div>"
            f"<div class='valeur'>{valeur}</div><div class='sous-texte'>{sous_texte}</div></div>")


def liste(elements):
    # Transforme une liste de phrases en liste à puces au format Markdown (un "- " devant chaque phrase)
    return "\n".join("- " + e for e in elements)


# ------------------------------------------------------------------
# 4. CHARGEMENT DU MODÈLE
# ------------------------------------------------------------------

# Relit le « paquet » enregistré dans le carnet (cellule 18)
paquet = joblib.load("modele_validation.joblib")
# Le modèle déjà entraîné
modele = paquet["modele"]
# La liste des colonnes, dans l'ordre exact attendu par le modèle
colonnes = paquet["colonnes"]
# La liste des UE connues
ues = paquet["ues"]
# Les statistiques par UE (moyenne de la SN, taux de validation)
stats_ue = paquet["stats_ue"]

# ------------------------------------------------------------------
# 5. EN-TÊTE
# ------------------------------------------------------------------

st.markdown(
    "<div class='hero'><span class='badge'>Outil pédagogique · Licence 3 Informatique</span>"
    "<h1>🎓 Réussir mon UE</h1>"
    "<p>Estime tes chances de valider, découvre la note de SN à viser et reçois un plan d'action personnalisé.</p></div>",
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# 6. FORMULAIRE
# ------------------------------------------------------------------

# st.form regroupe les champs : la page ne se met à jour que lorsqu'on clique sur le bouton
with st.form("formulaire"):
    st.markdown("### 📝 Ta situation")
    # Liste déroulante des UE. format_func décide du texte affiché pour chaque code ;
    # « lambda code: ... » est une mini-fonction écrite sur une ligne : à partir du code, elle renvoie « code — intitulé »
    ue = st.selectbox("UE", ues, format_func=lambda code: code + " — " + INTITULES.get(code, ""))
    # Deux colonnes côte à côte pour les deux notes
    colonne_1, colonne_2 = st.columns(2)
    with colonne_1:
        # Curseur de 0 à 20, valeur de départ 10, pas de 0,5
        cc = st.slider("Note de contrôle continu (CC)", 0.0, 20.0, 10.0, 0.5)
    with colonne_2:
        tpe = st.slider("Note de TPE", 0.0, 20.0, 10.0, 0.5)
    # Deux autres colonnes pour le temps de préparation
    colonne_3, colonne_4 = st.columns(2)
    with colonne_3:
        # Case numérique : nombre de jours restants avant la SN (de 1 à 120)
        jours = st.number_input("Jours restants avant la SN", min_value=1, max_value=120, value=14, step=1)
    with colonne_4:
        heures = st.slider("Heures de révision par jour", 0.5, 8.0, 2.0, 0.5)
    # Bouton d'envoi du formulaire : vaut True quand on clique dessus
    valider = st.form_submit_button("🔍 Analyser ma situation")

# ------------------------------------------------------------------
# 7. RÉSULTATS (affichés seulement après un clic sur le bouton)
# ------------------------------------------------------------------

if valider:
    # --- 7.1 Calculs ---
    # Tableau d'UNE ligne, avec toutes les colonnes du modèle remplies de 0
    ligne = pd.DataFrame([[0] * len(colonnes)], columns=colonnes)
    # Remplit la note de CC saisie
    ligne["note_cc"] = cc
    # Remplit la note de TPE saisie
    ligne["note_tpe"] = tpe
    # Met 1 dans la colonne de l'UE choisie (par exemple "ue_INF315") ; les autres UE restent à 0
    ligne["ue_" + ue] = 1
    # predict_proba donne [probabilité de non-validation, probabilité de validation] ; [0][1] prend la seconde
    proba = modele.predict_proba(ligne)[0][1]

    # Statistiques de l'UE choisie
    moy_ue = stats_ue[ue]["moy_sn"]
    taux_ue = stats_ue[ue]["taux"]
    # Calcul EXACT (pas une prédiction) : note de SN minimale pour atteindre 10 de moyenne
    # avec la formule du jury : 20 % CC + 10 % TPE + 70 % SN
    sn_min = (10 - 0.2 * cc - 0.1 * tpe) / 0.7

    # Niveau de confiance : une couleur et un mot selon la probabilité
    if proba >= 0.75:
        niveau, couleur = "Très probable", "#2BB673"
    elif proba >= 0.50:
        niveau, couleur = "Probable", "#1E63D6"
    elif proba >= 0.25:
        niveau, couleur = "Incertain", "#FF9F1C"
    else:
        niveau, couleur = "Difficile", "#E5484D"

    # --- 7.2 Carte de la probabilité ---
    # round(proba * 100) donne un pourcentage entier
    pourcentage = round(proba * 100)
    st.markdown(
        "<div class='carte'><div class='titre-carte'>Probabilité estimée de valider cette UE</div>"
        f"<div class='gros-chiffre' style='color:{couleur}'>{pourcentage} %</div>"
        f"<div class='barre'><div class='barre-remplie' style='width:{pourcentage}%;background:{couleur}'></div></div>"
        f"<span class='etiquette' style='background:{couleur}'>{niveau}</span></div>",
        unsafe_allow_html=True,
    )

    # --- 7.3 Trois cartes de chiffres ---
    carte_1, carte_2, carte_3 = st.columns(3)
    with carte_1:
        st.markdown(carte_valeur("SN minimale", f"{fr(sn_min)} / 20", "à obtenir à la SN pour valider"), unsafe_allow_html=True)
    with carte_2:
        st.markdown(carte_valeur("Moyenne de la SN", f"{fr(moy_ue)} / 20", "dans cette UE, promotion 2025/2026"), unsafe_allow_html=True)
    with carte_3:
        # :.0% écrit une proportion en pourcentage sans décimale (0.31 devient 31%)
        st.markdown(carte_valeur("Taux de validation", f"{taux_ue:.0%}", "des étudiants présents à la SN"), unsafe_allow_html=True)

    # --- 7.4 Échelle de 0 à 20 avec deux repères ---
    # Position (en %) du repère « moyenne de l'UE » sur l'échelle
    repere_moy = f"<div class='repere bas' style='left:{moy_ue / 20 * 100:.1f}%'><span>Moyenne de l'UE : {fr(moy_ue)}</span></div>"
    # Repère « à viser » : position de la note minimale de SN sur l'échelle
    repere_min = f"<div class='repere haut' style='left:{sn_min / 20 * 100:.1f}%'><span>À viser : {fr(sn_min)}</span></div>"
    st.markdown(
        "<div class='carte'><div class='titre-carte'>Ta note de SN sur l'échelle de 0 à 20</div>"
        f"<div class='piste'>{repere_min}{repere_moy}</div></div>",
        unsafe_allow_html=True,
    )

    # --- 7.5 Analyse de la situation (sert aux conseils) ---
    # Écart entre la note à viser et la moyenne de la SN dans l'UE
    # (avec la formule 20/10/70 et des notes de 0 à 20, la note minimale de SN est toujours comprise entre 5,7 et 14,3)
    ecart = sn_min - moy_ue
    if ecart <= -1:
        message = (f"Il te faut <b>{fr(sn_min)} / 20</b> à la SN, soit <b>{fr(-ecart)} point(s) de moins</b> que la moyenne de la SN dans cette UE. "
                   "L'objectif est accessible : sécurise-le avec une préparation régulière.")
        teinte = "vert"
    elif ecart <= 2:
        message = (f"Il te faut <b>{fr(sn_min)} / 20</b> à la SN, proche de la moyenne de la SN dans cette UE ({fr(moy_ue)}). "
                   "C'est réaliste avec une préparation sérieuse et ciblée.")
        teinte = "turquoise"
    else:
        message = (f"Il te faut <b>{fr(sn_min)} / 20</b> à la SN, soit <b>{fr(ecart)} points de plus</b> que la moyenne de la SN dans cette UE ({fr(moy_ue)}). "
                   "C'est exigeant, mais pas impossible : un plan précis fait la différence.")
        teinte = "orange"
    st.markdown(encart(message, teinte), unsafe_allow_html=True)

    # Si le modèle est pessimiste, on rassure et on oriente vers le dernier onglet
    if proba < 0.5:
        st.markdown(
            encart("<b>Le pronostic n'est pas un verdict.</b> Le modèle compare tes notes à celles de la promotion passée ; "
                   "il ne connaît pas le travail que tu vas fournir d'ici la SN. Ouvre l'onglet « 🆘 Si ça se présente mal » ci-dessous.", "orange"),
            unsafe_allow_html=True,
        )

    # --- 7.6 Onglets de prescriptions ---
    onglet_1, onglet_2, onglet_3, onglet_4 = st.tabs(
        ["🎯 Ton objectif", "📅 Plan de révision", "📝 Jour J", "🆘 Si ça se présente mal"]
    )

    # Onglet 1 : objectif et simulation « et si ? »
    with onglet_1:
        st.markdown("#### Ce que chaque point de SN rapporte")
        st.markdown(
            "La SN compte pour **70 %** de ta moyenne dans l'UE, contre 20 % pour la CC et 10 % pour le TPE. "
            "**Un point de plus à la SN ajoute 0,7 point à ta moyenne** : c'est de loin le levier le plus puissant qu'il te reste."
        )
        st.markdown("#### Et si j'obtiens... ?")
        # Construit une ligne de tableau pour chaque note de SN possible
        lignes = []
        for sn in [6, 8, 10, 12, 14, 16, 18]:
            moyenne = 0.2 * cc + 0.1 * tpe + 0.7 * sn
            # Validé si la moyenne arrondie à 2 décimales atteint 10 (règle du PV)
            verdict = "✅ Validé" if round(moyenne, 2) >= 10 else "❌ Non validé"
            lignes.append({"Si j'obtiens à la SN": f"{sn} / 20", "Ta moyenne serait de": fr(moyenne, 2) + " / 20", "Résultat": verdict})
        # st.table affiche un tableau ; set_index met la première colonne en tête de ligne
        st.table(pd.DataFrame(lignes).set_index("Si j'obtiens à la SN"))

    # Onglet 2 : plan de révision et conseils par matière
    with onglet_2:
        total = jours * heures
        st.markdown(f"#### Ton budget de révision : environ **{fr(total, 0)} heures** ({jours} jours × {fr(heures)} h)")
        if jours < 4:
            st.markdown(
                encart("<b>Délai court : va à l'essentiel.</b> Fais d'abord les sujets d'examen des années passées, "
                       "reprends uniquement les chapitres où tu perds le plus de points et dors suffisamment.", "orange"),
                unsafe_allow_html=True,
            )
        else:
            # Répartition des jours : 40 % / 40 % / 20 %
            jours_1 = round(jours * 0.4)
            jours_3 = round(jours * 0.2)
            jours_2 = jours - jours_1 - jours_3
            st.markdown(
                encart(f"<b>Phase 1 · Reprendre et comprendre</b> ({jours_1} j, ≈ {fr(total * 0.4, 0)} h)<br>"
                       "Relis le cours, note les notions floues, refais les exercices de TD sans regarder la correction.", "turquoise")
                + encart(f"<b>Phase 2 · S'entraîner en conditions réelles</b> ({jours_2} j, ≈ {fr(total * 0.4, 0)} h)<br>"
                         "Fais des sujets d'examen passés, chronomètre en main, puis corrige-les en détail.", ""),
                unsafe_allow_html=True,
            )
            st.markdown(
                encart(f"<b>Phase 3 · Consolider</b> ({jours_3} j, ≈ {fr(total * 0.2, 0)} h)<br>"
                       "Relis ton cahier d'erreurs, fais des fiches rapides, un dernier sujet complet, puis une vraie nuit de sommeil avant l'épreuve.", "vert"),
                unsafe_allow_html=True,
            )
        st.markdown("#### Les méthodes qui marchent le mieux")
        st.markdown(liste([
            "**Te tester** plutôt que relire : ferme le cours et essaie de refaire l'exercice ou de réciter la définition.",
            "**Espacer** tes révisions : reviens sur chaque chapitre quelques jours plus tard, puis une semaine après.",
            "**Tenir un cahier d'erreurs** : note chaque erreur, la bonne méthode, et relis-le avant l'examen.",
            "**Expliquer à voix haute** ou à un camarade : si tu ne sais pas expliquer, tu n'as pas encore compris.",
            "**Alterner** les chapitres et les types d'exercices au lieu de tout faire d'un bloc.",
            "**Travailler par séquences de 45 à 60 minutes**, avec de vraies pauses, sans téléphone.",
        ]))
        st.markdown(f"#### Conseils pour {ue} · {INTITULES.get(ue, '')}")
        st.markdown(liste(CONSEILS_UE.get(ue, [])))
        st.caption("Conseils généraux selon l'intitulé de l'UE : adapte-les au contenu réel de ton cours.")

    # Onglet 3 : le jour de l'examen
    with onglet_3:
        st.markdown("#### La veille")
        st.markdown(liste([
            "Prépare ton matériel, ta pièce d'identité et ta convocation, et vérifie l'heure et la salle.",
            "Fais une dernière relecture légère (ton cahier d'erreurs), pas de nouveau chapitre.",
            "Dors suffisamment : un cerveau reposé rapporte plus de points qu'une nuit blanche.",
        ]))
        st.markdown("#### Pendant l'épreuve")
        st.markdown(liste([
            "**Lis tout le sujet** avant de commencer (5 minutes) et repère les questions les plus rentables.",
            "**Commence par ce que tu maîtrises** : cela donne confiance et sécurise des points.",
            "**Répartis ton temps** selon le barème : ne passe pas 30 minutes sur une question à 2 points.",
            "**Ne laisse rien en blanc** : une démarche partielle bien présentée peut rapporter des points.",
            "**Soigne la présentation** : réponses numérotées, résultats encadrés, écriture lisible.",
            "**Garde 10 minutes pour relire** : erreurs de calcul, unités, questions oubliées.",
            "En cas de blocage ou de stress : respire profondément, passe à la question suivante, reviens-y ensuite.",
        ]))

    # Onglet 4 : que faire si le pronostic est mauvais
    with onglet_4:
        st.markdown("#### Un pronostic n'est pas un destin")
        st.markdown(
            "Le modèle ne voit que tes notes et celles de la promotion précédente. Il ne sait rien de ton travail futur, "
            "de ta méthode ni de l'aide que tu peux aller chercher. Voici comment reprendre la main :"
        )
        st.markdown(liste([
            "**Transforme l'objectif en chiffre concret** : ta note minimale de SN est affichée plus haut. Découpe-la en points à aller chercher, chapitre par chapitre.",
            "**Vise d'abord les points les plus rentables** : repère les 3 ou 4 chapitres qui tombent souvent à l'examen et que tu maîtrises à moitié. Mieux vaut bien en maîtriser quelques-uns que survoler tout.",
            "**Comprends où tu as perdu des points en CC** : redemande ta copie ou la correction, et identifie les erreurs qui reviennent.",
            "**Fais les sujets des années précédentes** et corrige-les en détail : c'est la meilleure préparation à la forme réelle de l'épreuve.",
            "**Demande de l'aide tôt** : pose des questions précises à ton enseignant ou à un chargé de TD, rejoins ou monte un groupe de travail avec des camarades plus avancés.",
            "**Fais le point sur tes autres UE** : ne sacrifie pas tout à une seule UE. Garde un équilibre pour ne pas fragiliser le reste de ton semestre.",
            "**Informe-toi sur les possibilités de ton établissement** (rattrapage, compensation, reprise) : les règles varient, mieux vaut les connaître à l'avance.",
            "**Prends soin de toi** : sommeil, repas, pauses. Si le stress devient trop lourd, parles-en à une personne de confiance ou au service d'accompagnement de ton établissement.",
        ]))
        st.markdown(
            encart("<b>Rappel :</b> la SN pèse 70 % de ta moyenne. Chaque point gagné à la SN en vaut 0,7 sur ta moyenne finale : "
                   "il reste donc beaucoup de marge pour renverser la situation.", "vert"),
            unsafe_allow_html=True,
        )

# ------------------------------------------------------------------
# 8. EXPLICATIONS ET AVERTISSEMENTS (toujours visibles)
# ------------------------------------------------------------------

# Bloc repliable « Comment ça marche ? »
with st.expander("ℹ️ Comment ça marche ?"):
    st.markdown(liste([
        "**Le calcul de la SN minimale** est exact : il applique la formule du jury, 20 % CC + 10 % TPE + 70 % SN.",
        "**La probabilité** vient d'un modèle de régression logistique entraîné sur les notes de la promotion 2025/2026 (L3 Informatique). Il utilise l'UE, la CC et le TPE.",
        "**Sa fiabilité** est estimée à environ 84 % de bonnes réponses lors des tests, donc il se trompe parfois.",
        "**Les moyennes et taux par UE** sont calculés sur les étudiants présents à la SN. Aucune donnée individuelle n'est publiée dans cette application.",
    ]))

# Avertissement en petits caractères, en bas de page
st.caption("Outil pédagogique basé sur les données d'une seule session. Il ne remplace pas les résultats officiels et ne doit servir à aucune décision concernant un étudiant.")
