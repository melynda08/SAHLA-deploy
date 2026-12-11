# SAHLA — Qui fait quoi

Mis à jour le vendredi 11/12 par Moncef. Rôles du PDF `SAHLA_Team_Tasks`, état réel du dépôt.

## Où on en est

- La branche `integration-2` (PR vers `main`) contient :
  - le backend : routes et règles d'Anis, IA d'Henna (avec ses vraies procédures ANAE/CASNOS/DGI), lecture de documents d'Imene ;
  - le front de Linda dans **`frontend/`** (HTML/JS, dernière version) ;
  - la présentation d'Anis dans **`presentation/`**.

  **Les 240 tests passent.**
- Le contrat est en **v1.0.1** (`contract/openapi.yaml`).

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
python -m pytest                  # 240 tests
uvicorn app.main:app --reload     # http://localhost:8000/api/v1/health
```

**La clé API :**
- Copie `.env.example` en `.env` **à la racine du projet** et mets la clé dans `GOOGLE_API_KEY`. Moncef te la donne en privé.
- Sans clé, le serveur tourne en mode démo.
- Avec une clé, ajoute aussi `JWT_SECRET` (au moins 32 caractères), sinon le serveur refuse de démarrer :
  `python -c "import secrets; print(secrets.token_urlsafe(32))"`

---

## Moncef — Personne 1 (backend + contrat)
- [x] Intégration Anis + Henna + Imene (branche `integration`, fusionnée)
- [x] Intégration 2 : nouvelle IA d'Henna + front de Linda + présentation d'Anis (branche `integration-2`)
- [ ] Fusionner la PR `integration-2` dans `main`
- [ ] Lancer `schemathesis` sur les routes P0 et cocher le tableau de `contract/README.md`
- [ ] Brancher le front sur le vrai backend et tester tout le parcours de la démo

## Henna — Personne 2 (IA de l'assistant)
- [x] Questions texte et voix, traduction, voix de synthèse : c'est ta version qui est gardée
- [ ] Enregistrer 1 ou 2 vraies questions vocales en darija dans `backend/data/demo/questions/<id>.webm`
- [ ] Avec la vraie clé, lancer :
  - `python -m scripts.demo_record --procedure-id anae-registration` (questions vocales + documents) ;
  - `scripts/ai_record_demo.py` (questions texte).
- [ ] Faire relire la darija des messages fixes (`app/ai/messages.py`, `app/rules/messages.py`)

## Imene — Personne 3 (lecture des documents)
- [x] Ta lecture est branchée sur la route d'analyse (via `app/ai_runtime.py`)
- [ ] Tester sur les documents de démo dès qu'ils existent, puis les enregistrer (`demo_record`)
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
- [ ] Question vocale : bouton micro (`MediaRecorder`) → `POST /assistant/ask-audio`
- [ ] Afficher `name_variant` (« le nom est écrit différemment, l'agent vérifiera »)
- [ ] Tester le parcours sur le vrai backend : question → dossier → documents de démo → verdict → QR

## Personne 6 — documents de démo : ⚠️ PERSONNE
Listes officielles → Henna (faites, en cours de relecture). Slides → Anis (`presentation/`).
- [ ] **Documents de démo**, à faire en premier :
  - citoyenne fictive « Fatima Benali », filigrane « SPECIMEN — DEMO » ;
  - un document expiré, un document avec le nom écrit « Fatma » ;
  - à ranger dans `backend/data/demo/documents/<id>/`.
- [ ] **2 répétitions du pitch** ce soir

Proposition : documents de démo → Imene.

## Planning

| Quand | Quoi |
|---|---|
| Vendredi après-midi | Fusion, documents de démo, enregistrements de démo, écrans |
| Vendredi soir | Parcours complet testé, slides, 2 répétitions |
| Samedi matin | Test sur les vrais appareils, vidéo de secours, arriver tôt |
