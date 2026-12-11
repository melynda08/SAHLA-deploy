# SAHLA — Qui fait quoi

Mis à jour le vendredi 11/12 par Moncef. Rôles du PDF `SAHLA_Team_Tasks`, état réel du dépôt.

## Où on en est

- `main` contient :
  - le backend : routes et règles d'Anis, IA d'Henna (avec ses vraies procédures ANAE/CASNOS/DGI), lecture de documents d'Imene ;
  - le front de Linda dans **`frontend/`** (HTML/JS, dernière version) ;
  - la présentation d'Anis dans **`presentation/`**.

  **Les 244 tests passent.** Tout le parcours de la démo marche en local (vidéo faite par Moncef).
- Le contrat est en **v1.0.2** (`contract/openapi.yaml`) : nouveau code `checked_at_counter`.

**Décisions du point final (Moncef) :**
- **La démo se fait sur « Ouverture du dossier fiscal » (DGI)** : 6 vraies pièces, source officielle précise.
- **Conditions ≠ documents** : les 3 conditions ANAE (âge, nationalité, activité) sont « vérifiées au guichet »
  (`checked_at_counter`), jamais bloquantes. SAHLA ne décide jamais de l'éligibilité.
- **ANAE et CASNOS repassent en `to_verify`** : `verified_by` doit être le nom de la personne qui a lu la page officielle.
- **Toute l'IA passe par Gemini** : questions texte et voix, lecture des documents, traduction de la note de l'agent.
  Aucun modèle Gemini de voix (TTS) n'est disponible sur notre clé : la lecture à voix haute utilise la voix du navigateur.
- **On garde Groq, ElevenLabs et Azure** en option (documentés dans `SPEC.md` §5 et `.env.example`). Seul le texte des
  questions/réponses part chez eux, jamais les images de documents.

## Qui touche à quoi

Chacun ne modifie que ses fichiers. On ne code plus deux fois la même chose.

| Fichiers | Propriétaire |
|---|---|
| `backend/app/api/`, `main.py`, `config.py`, `ai_runtime.py`, `contract/` | **Moncef** (P1) |
| `backend/app/ai/` : assistant, traduction, voix, client Gemini | **Henna** (P2) |
| `backend/app/ai/extract_document.py`, `extraction_gemini.py` | **Imene** (P3) |
| `backend/app/rules/` + écrans de l'agent | **Anis** (P4) |
| `frontend/` : écrans du citoyen + borne | **Linda** (P5) |
| `presentation/` : slides du pitch | **Anis** |
| `backend/data/procedures/` | **Henna** |
| `backend/data/demo/documents/` | **P6 : personne pour l'instant** |

Pour changer un fichier qui n'est pas à toi, demande à son propriétaire.

## Règles git

1. **Personne ne pousse sur `main`.** Une branche par personne, puis une Pull Request, et Moncef fusionne.
2. Avant de coder : `git checkout main && git pull`, puis `git checkout -b <ta-branche>`.
3. **Python 3.12.**
4. Les tests n'appellent jamais d'IA : `backend/tests/conftest.py` masque les clés (Gemini, Groq, ElevenLabs, Azure).

## Lancer le backend

```bash
cd backend
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python -m pytest                  # 244 tests
uvicorn app.main:app --reload     # http://localhost:8000/api/v1/health
```

**La clé API :**
- Copie `.env.example` en `.env` **à la racine du projet** et mets la clé dans `GOOGLE_API_KEY`. Moncef te la donne en privé.
- Sans clé, le serveur tourne en mode démo.
- Avec une clé, ajoute aussi `JWT_SECRET` (au moins 32 caractères), sinon le serveur refuse de démarrer :
  `python -c "import secrets; print(secrets.token_urlsafe(32))"`

**Lancer la démo en local :**
```bash
cd backend && python -m scripts.seed --email agent@sahla.demo --name "Agent démo" --office "DGI"   # compte agent
uvicorn app.main:app --port 8000          # API
cd ../frontend && python3 -m http.server 3000   # front : http://localhost:3000
```
Parcours : question en darija → dossier « Ouverture du dossier fiscal » au nom de **Fatima Benali** →
« Essayer les documents de démonstration » → carte expirée + « Fatma » → « Retirer » la carte expirée, ajouter
la valide → QR → espace agent (code du dossier) → valider. Second dossier avec 3 pièces → liste des manquants.

---

## Moncef — Personne 1 (backend + contrat)
- [x] Intégration Anis + Henna + Imene (branche `integration`, fusionnée)
- [x] Intégration 2 : nouvelle IA d'Henna + front de Linda + présentation d'Anis (branche `integration-2`)
- [x] Fusionner la PR `integration-2` dans `main`
- [ ] Lancer `schemathesis` sur les routes P0 et cocher le tableau de `contract/README.md`
- [x] Point final : conditions au guichet, démo sur DGI, voix Azure/ElevenLabs branchées, documents de démo
- [x] Parcours complet testé en local + vidéo
- [ ] Routes P1 : `/deadlines`, `/deadlines/{id}/ics`, `/cases/{code}/signature` (les écrans existent, pas les routes)

## Henna — Personne 2 (IA de l'assistant)
- [x] Questions texte et voix, traduction, voix de synthèse : c'est ta version qui est gardée
- [ ] Enregistrer 1 ou 2 vraies questions vocales en darija dans `backend/data/demo/questions/<id>.webm`
- [ ] Avec la vraie clé, lancer :
  - `python -m scripts.demo_record --procedure-id anae-registration` (questions vocales + documents) ;
  - `scripts/ai_record_demo.py` (questions texte).
- [ ] Faire relire la darija des messages fixes (`app/ai/messages.py`, `app/rules/messages.py`), dont le nouveau `checked_at_counter`
- [ ] **Procédures** : relire les pages officielles ANAE et CASNOS. Si c'est confirmé : `status: verified` + **ton nom**
  dans `verified_by`, et pour ANAE l'URL de la page exacte (pas la page d'accueil).

## Imene — Personne 3 (lecture des documents)
- [x] Ta lecture est branchée sur la route d'analyse (via `app/ai_runtime.py`)
- [x] Documents de démo enregistrés avec ta lecture (7 documents DGI, tous bien reconnus)
- [ ] Si le temps le permet : faire passer `extraction_gemini.py` par le client Gemini d'Henna (prévu dans `EXTRACTION.md`)

## Anis — Personne 4 (règles + écrans de l'agent)
- [x] Les règles (dates, noms + `name_variant`, verdict, messages) et toutes les routes du backend. Merci !
- ⚠️ **Ne plus modifier `backend/app/ai/`.** Ta version de l'IA a été remplacée par celles d'Henna et d'Imene.
- [ ] Partie B, les écrans de l'agent, dans le même front que Linda :
  - connexion ;
  - scan du QR ou saisie du code ;
  - vue du dossier en 2 colonnes ;
  - valider, ou envoyer la liste de ce qui manque.

## Linda — Personne 5 (écrans du citoyen + borne)
- [x] Son corrigé (`new URL(sahla.apiBase + response.audio_url)`)
- [x] Écran Ask : questions de démo
- [x] Front rangé dans `frontend/` sur `main` (HTML/JS, pas Next.js)
- ⚠️ **Désormais, travaille dans `frontend/` à partir de `main`** (`git checkout main && git pull`, puis une branche).
  Plus d'upload à la racine : ça ramenait un ancien `SPEC.md`.
- [x] Question vocale : le micro enregistre (`MediaRecorder`) et envoie à Gemini (`POST /assistant/ask-audio`), réponse lue à voix haute (ajouté par Moncef, à relire)
- [x] `name_variant` + `checked_at_counter` affichés ; bouton « Retirer » un document ; nom de la pièce dans le verdict ;
  code du dossier en haut de la vue agent (ajoutés par Moncef pour la démo, à relire)
- [x] Parcours testé sur le vrai backend
- [x] Passe design « unslop » (méthode [unslop](https://github.com/heydamir/unslop) de Damir Sokolovsky, CC BY 4.0, ajoutée par Moncef, à relire) :
  police Readex Pro (arabe + latin) et IBM Plex Mono pour le code du dossier ; graisses 400/500 ;
  icônes en trait à la place des emoji ; statuts en pastille + texte ; espacements sur une grille de 4 px ;
  un hero avec un exemple de dossier DGI (G8 conforme, « Fatma », carte expirée) ; code `SAH-…` affiché comme un ticket de guichet ;
  `lang="ar-DZ"` en darija ; les boutons cachés (`hidden`) ne s'affichent plus.
  **Linda / Henna : relire les nouveaux textes du hero et des services en arabe et en darija.**

## Personne 6 — documents de démo + pitch
Listes officielles → Henna (relecture en cours). Slides → Anis (`presentation/`).
- [x] **Documents de démo** (Moncef) : 7 documents fictifs DGI au nom de « Fatima Benali », filigrane
  « SPECIMEN — DEMO », carte d'identité expirée + valide, acte de naissance au nom « Fatma ».
  Dans `backend/data/demo/documents/`, noms affichés dans `labels.json`.
- [ ] **2 répétitions du pitch** ce soir, sur le parcours ci-dessus

## Planning

| Quand | Quoi |
|---|---|
| Vendredi après-midi | Fusion, documents de démo, enregistrements de démo, écrans |
| Vendredi soir | Parcours complet testé, slides, 2 répétitions |
| Samedi matin | Test sur les vrais appareils, vidéo de secours, arriver tôt |
