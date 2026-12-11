# SAHLA — Qui fait quoi

Mis à jour le vendredi 11/12 par Moncef. Rôles du PDF `SAHLA_Team_Tasks`, état réel du dépôt.

## Où on en est

- Le backend est complet sur la branche `integration`. Il contient :
  - les routes et les règles d'Anis ;
  - l'IA de l'assistant d'Henna ;
  - la lecture de documents d'Imene.

  **Les 186 tests passent.** Une fois fusionnée, la branche `integration` devient `main`.
- Le front est sur la branche `frontend` (HTML/JS). Il n'est pas encore fusionné.
- Le contrat est en **v1.0.1** (`contract/openapi.yaml`).

## Qui touche à quoi

Chacun ne modifie que ses fichiers. On ne code plus deux fois la même chose.

| Fichiers | Propriétaire |
|---|---|
| `backend/app/api/`, `main.py`, `config.py`, `ai_runtime.py`, `contract/` | **Moncef** (P1) |
| `backend/app/ai/` : assistant, traduction, voix, client Gemini | **Henna** (P2) |
| `backend/app/ai/extract_document.py`, `extraction_gemini.py` | **Imene** (P3) |
| `backend/app/rules/` + écrans de l'agent | **Anis** (P4) |
| Front : écrans du citoyen + borne | **Linda** (P5) |
| `backend/data/procedures/`, `backend/data/demo/documents/`, slides | **P6 : personne pour l'instant** |

Pour changer un fichier qui n'est pas à toi, demande à son propriétaire.

## Règles git

1. **Personne ne pousse sur `main`.** Une branche par personne, puis une Pull Request, et Moncef fusionne.
2. Avant de coder : `git checkout main && git pull`, puis `git checkout -b <ta-branche>`.
3. **Python 3.12.**
4. Les tests n'appellent jamais Gemini : `backend/tests/conftest.py` masque la clé.

## Lancer le backend

```bash
cd backend
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python -m pytest                  # 186 tests
uvicorn app.main:app --reload     # http://localhost:8000/api/v1/health
```

**La clé API :**
- Copie `.env.example` en `.env` **à la racine du projet** et mets la clé dans `GOOGLE_API_KEY`. Moncef te la donne en privé.
- Sans clé, le serveur tourne en mode démo.
- Avec une clé, ajoute aussi `JWT_SECRET` (au moins 32 caractères), sinon le serveur refuse de démarrer :
  `python -c "import secrets; print(secrets.token_urlsafe(32))"`

---

## Moncef — Personne 1 (backend + contrat)
- [x] Intégration Anis + Henna + Imene (branche `integration`)
- [ ] Fusionner la PR `integration` dans `main`
- [ ] Lancer `schemathesis` sur les routes P0 et cocher le tableau de `contract/README.md`
- [ ] Brancher le front sur le vrai backend et tester tout le parcours de la démo

## Henna — Personne 2 (IA de l'assistant)
- [x] Questions texte et voix, traduction, voix de synthèse : c'est ta version qui est gardée
- [ ] Enregistrer 1 ou 2 vraies questions vocales en darija dans `backend/data/demo/questions/<id>.webm`
- [ ] Avec la vraie clé, lancer :
  - `python -m scripts.demo_record --procedure-id auto-entrepreneur-registration` (questions vocales + documents) ;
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
- [ ] Confirmer que la branche `frontend` (compte `casicamillia-sys`) est bien ton travail
- [ ] Corriger le son, `workflows.js` ligne 914 : `new URL(sahla.apiBase + response.audio_url)`
  (sinon le `/` du début fait perdre `/api/v1`)
- [ ] Écran Ask : gros boutons « questions de démo » + badge « pré-enregistré »
- [ ] Tester le parcours sur le vrai backend : question → dossier → documents de démo → verdict → QR
- [ ] À décider avec Moncef : on garde le HTML/JS au lieu de Next.js, et on range le front dans `frontend/`

## Personne 6 — listes officielles + documents de démo + pitch : ⚠️ PERSONNE
- [ ] **Documents de démo**, à faire en premier :
  - citoyenne fictive « Fatima Benali », filigrane « SPECIMEN — DEMO » ;
  - un document expiré, un document avec le nom écrit « Fatma » ;
  - à ranger dans `backend/data/demo/documents/<id>/`.
- [ ] **Listes officielles** ANAE/DGI/CASNOS, avec leurs sources, dans `backend/data/procedures/*.json`. Jamais de mémoire : ce qui n'est pas vérifié reste `to_verify`.
- [ ] **Slides + 2 répétitions du pitch** ce soir

Proposition : documents de démo → Imene, listes officielles → Henna, pitch → Moncef.

## Planning

| Quand | Quoi |
|---|---|
| Vendredi après-midi | Fusion, documents de démo, enregistrements de démo, écrans |
| Vendredi soir | Parcours complet testé, slides, 2 répétitions |
| Samedi matin | Test sur les vrais appareils, vidéo de secours, arriver tôt |
