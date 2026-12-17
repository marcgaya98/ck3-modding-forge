# CK3 Modding Forge — Character & Persistent DNA Studio

Eina web de modding per a **Crusader Kings III (Clausewitz Engine)** dissenyada sota **Clean Architecture (Ports & Adapters)**, principis **SOLID** i **Clean Code**.

---

## Funcionalitats Principals

1. **Catàleg Base CK3 + Parser Clausewitz (`.txt`) (Fase 1)**
   - Catàleg Vanilla CK3 integrat amb trets de personalitat (i regles d'exclusió mútua d'oposats), trets d'educació (`education_*_1..5`), trets secundaris, cultures i religions amb àlies multilingües, i els gens morfològics/colors/accessoris de Clausewitz.
   - Selector de compatibilitat de mods: **Vanilla CK3**, **RICE** (*Regional Immersion & Cultural Enrichment*) i **Historical Figure Mod**.
   - Parser lèxic i sintàctic d'arxius Clausewitz (`.txt` amb suport UTF-8 BOM i comentaris `#`) per importar directament `00_traits.txt`, cultures, religions o `common/dna_data/*.txt` des de la interfície web.

2. **Mòdul 1: Creador de Codi de Personatges (`Viquipèdia → history/characters/`) (Fase 2)**
   - Extracció multilingüe d'articles de la Viquipèdia (`ca.wikipedia.org`, `es.wikipedia.org`, `en.wikipedia.org`, etc.) via MediaWiki API + `BeautifulSoup` (Infobox, dates de naixement/mort, dinastia, pares, cònjuges, retrat i paràgrafs inicials).
   - Mapeig estructurat amb **Google Gemini API** (`google-genai` JSON Schema) cap a IDs vàlids del catàleg actiu, amb motor heurístic local de respatler si no es configura `GEMINI_API_KEY`.
   - Generació amb sintaxi exacta de Paradox Clausewitz, ressaltat de sintaxi, botó de copiar i descàrrega directa `.txt`.

3. **Mòdul 2: Creador de DNA (`Retrat → Ruler Designer & Persistent DNA`) (Fase 3)**
   - **MediaPipe Face Mesh (`FaceLandmarker`, 468+ punts 3D)** per calcular ràtios facials biomètriques normalitzades a l'escala `0..255` de Clausewitz (neutre `127`).
   - **Correcció automàtica de simetria 3D per a quadres en perspectiva 3/4**: estima els angles de rotació *Yaw* i *Roll* i compensa l'escurçament perspectiu típic dels retrats medievals i renaixentistes.
   - **Mostreig de Paleta UV (OpenCV)**: extreu els colors medians de pell, iris i cabell convertits a coordenades `(U, V)` de paleta CK3.
   - **Anàlisi Multimodal (Gemini Vision + respatler OpenCV)**: assigna plantilles de pentinats (`hairstyles`), barbes (`beards`), textura cutània (`complexion`) i edat (`gene_age`).
   - Doble eixida: bloc **`ruler_designer_...`** per al botó *Paste DNA* dins del joc i bloc **`common/dna_data/`** per a mods.

---

## Arquitectura del Projecte

```text
crusader-kings-3/
├── backend/                  # Python 3.12 + FastAPI (Clean Architecture)
│   ├── app/
│   │   ├── domain/           # Entitats immutables, regles pures, simetria 3D i Ports (Protocols)
│   │   ├── application/      # Casos d'ús orquestradors (SRP / DIP)
│   │   ├── infrastructure/   # Adapters: Clausewitz Parser, Wikipedia, Gemini, MediaPipe, OpenCV, Serializers
│   │   └── presentation/     # Routers FastAPI, DTOs Pydantic i gestió d'errors de domini
│   └── tests/                # Tests unitaris i d'integració (pytest)
└── frontend/                 # React 18 + TypeScript estricte + Vite + Tailwind CSS
    └── src/
        ├── domain/           # Models i contractes de Gateway (ISP / DIP)
        ├── application/      # Custom hooks d'estat dels mòduls
        ├── infrastructure/   # Client REST i ressaltador lèxic Clausewitz
        └── presentation/     # Interfície fosca estil Paradox Launcher
```

---

## Posada en Marxa

### 1. Backend (FastAPI)

```bash
cd backend
cp .env.example .env
# Opcional: afegeix GEMINI_API_KEY=... a .env (o introdueix-la des de la icona de clau a la web)

uv sync
.venv/bin/uvicorn app.main:app --reload --port 8000
```

> Si en un entorn nou falta el model `assets/models/face_landmarker.task`, descarrega'l amb:
> ```bash
> curl -fL -o assets/models/face_landmarker.task \
>   https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
> ```

### 2. Frontend (React + Vite + Tailwind CSS)

```bash
cd frontend
npm install
npm run dev
```

Obre `http://localhost:5173` al navegador (Vite redirigeix `/api` cap a `http://127.0.0.1:8000`).

---

## Execució de Proves Automatitzades

```bash
# Backend (unitaris + integració FastAPI)
backend/.venv/bin/pytest backend/tests -v

# Frontend (Vitest + TypeScript + Build de producció)
npm --prefix frontend test
npm --prefix frontend run build
```
