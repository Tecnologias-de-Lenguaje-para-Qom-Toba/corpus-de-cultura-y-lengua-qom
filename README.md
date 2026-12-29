<div align="center">

# Corpus de cultura y lengua qom

![Release](https://img.shields.io/badge/release-v1-1f6feb)
![Items](https://img.shields.io/badge/audio-228%20items%20%7C%2015.40%20h-2ea44f)
![Language](https://img.shields.io/badge/ISO%20639--3-tob-6f42c1)
![Data License](https://img.shields.io/badge/data-CC%20BY--NC--SA%204.0-d97706)
![Code License](https://img.shields.io/badge/code-CC%20BY%204.0-0969da)

</div>

**EN:** This repository accompanies the release of **Corpus de cultura y lengua qom** (*Qom Culture and Language Corpus*), developed as part of a **Lacuna Fund** funded project. It provides the scripts needed to unpack, validate, and inspect the audio-text mappings from the Zenodo deposit.

**ES:** Este repositorio acompaña la publicación de **Corpus de cultura y lengua qom**, desarrollado en el marco del proyecto financiado por **Lacuna Fund**. Incluye los scripts necesarios para descomprimir, validar e inspeccionar los pares de audio y texto a partir de la descarga en Zenodo.

## Links Summary / Resumen de Enlaces

| Resource / Recurso | Link / Enlace | What you will find / Qué contiene |
|---|---|---|
| **Zenodo Dataset Deposit / Depósito de datos en Zenodo** | [Zenodo Deposit](https://zenodo.org/records/ZENODO_RECORD_ID) | Audio archives (`corpus1_alta` & `corpus2_baja`), `mapping.jsonl`, `metadata.tsv`, and `speakers.tsv` (`CC BY-NC-SA 4.0`, access approval required). / Archivos de audio, mapeos audio-texto y metadatos (`CC BY-NC-SA 4.0`, requiere aprobación de acceso). |
| **Data Statement & Datasheet** | [Data Statement & Datasheet](https://zenodo.org/records/ZENODO_RECORD_ID) | Detailed corpus documentation: speaker demographics, collection campaigns, recording setup, linguistic varieties, annotation protocol, and ethics/governance notes. / Documentación detallada del corpus: perfil de hablantes, campañas de recolección, variedades lingüísticas, protocolo de anotación y gobernanza. |
| **Builder Code / Código de construcción** | [This repository / Este repositorio](./) | Corpus assembly and verification scripts (`setup_from_zenodo.py`, `verify_mapping.py`, `export_to_16k.py`) and tests (`CC BY 4.0`). / Scripts de armado y verificación del corpus (`setup_from_zenodo.py`, `verify_mapping.py`, `export_to_16k.py`) y pruebas (`CC BY 4.0`). |

> [!NOTE]
> **Scope (EN):** This is the **first raw release (v1)**, providing the **audio-text mapping** across all included transcribed recordings (with speaker, speech-type, and recording metadata). Future iterations are in progress and will provide adequate partitions, filtering, and preprocessing for further work such as automatic speech recognition. Meanwhile, downstream users may filter or partition recordings according to their research or educational goals.
>
> **Alcance (ES):** Esta es la **primera versión en bruto (v1)**, que presenta el **mapeo entre audio y texto** de las grabaciones transcritas incluidas en esta entrega (junto con metadatos de hablante, tipo de habla y grabación). Hay futuras iteraciones en curso que ofrecerán particiones, filtrado y preprocesamiento adecuados para trabajos posteriores, como el reconocimiento automático del habla. Mientras tanto, quienes utilicen el corpus pueden filtrar o particionar las grabaciones según sus objetivos de investigación o educativos.

---

## Corpus Summary / Resumen del Corpus (v1)

| Subcorpus | Description / Descripción | Items / Ítems | Duration / Duración |
|---|---|---:|---:|
| **Corpus 1 (*alta calidad*)** | Dedicated-equipment interviews & readings across multiple sessions (`96 kHz` mono PCM WAV, `16/32-bit`) / Entrevistas y lecturas con equipo dedicado (WAV PCM mono de `96 kHz`, `16/32 bits`) | **158** | **4.36 h** (`4.361 h`) |
| **Corpus 2 (*baja calidad*)** | Community mobile field recordings across 4 Qom varieties (unsegmented audio, `16 kHz` mono PCM WAV; includes `3` `multi_speaker` recordings) / Grabaciones comunitarias en dispositivos móviles en 4 variedades del qom (audio sin segmentar en WAV PCM mono de `16 kHz`; incluye `3` grabaciones `multi_speaker`) | **70** | **11.04 h** (`11.036 h`) |
| **Combined Total / Total** | 21 anonymized speakers (`M-01..M-15`, `F-01..F-06`) / 21 hablantes anonimizados | **228** | **15.40 h** (`15.397 h`) |

- **Corpus 1 speech types / tipos de habla:** `spontaneous` / espontánea (`99`, `3.14 h`), `conversational` / conversacional (`35`, `0.67 h`), `read` / lectura (`24`, `0.56 h`).
- **Corpus 2 speech types / tipos de habla:** `spontaneous` / espontánea (`64`, `10.27 h`), `conversational` / conversacional (`6`, `0.76 h`).
- **Qom varieties / variedades del qom:** Documented in metadata (`tacshec`, `no'olgaxanaq`, `l'añaxashec`, `dapigueml'ec`).
- **Documentation / Documentación adjunta:** Accompanying **Data Statement / Datasheet** in the Zenodo deposit.

<details>
<summary><strong>Gender & Age Overview / Distribución por Género y Edad</strong></summary>

Four speakers (`F-01`, `M-02`, `M-03`, `M-04`) contribute recordings to both subcorpora (`21` unique speakers total: `15 M`, `6 F`). *(Cuatro hablantes participan en ambos subcorpus; `21` hablantes únicos en total: `15 M`, `6 F`.)*

| Subcorpus | Gender / Género | Speakers / Hablantes | Items / Ítems | Duration / Duración |
|---|---|---:|---:|---:|
| **Corpus 1 (*alta calidad*)** | Male (`M`) | 5 | 89 | 3.44 h |
| **Corpus 1 (*alta calidad*)** | Female (`F`) | 3 | 69 | 0.92 h |
| **Corpus 2 (*baja calidad*)** | Male (`M`) | 13 | 54 | 9.98 h |
| **Corpus 2 (*baja calidad*)** | Female (`F`) | 4 | 16 | 1.06 h |
| **Unique Total / Total único** | `15 M` / `6 F` | **21** | **228** | **15.40 h** |

| Age Range / Rango etario | Corpus 1 (*Speakers, Items, Hours*) | Corpus 2 (*Speakers, Items, Hours*) |
|---|---:|---:|
| `20-30` | - | 3 (`8`, `0.87 h`) |
| `30-40` | - | 4 (`27`, `4.07 h`) |
| `40-50` | - | 3 (`11`, `0.65 h`) |
| `50-60` | 4 (`61`, `1.33 h`) | 5 (`22`, `5.21 h`) |
| `60-70` | 3 (`90`, `2.59 h`) | 2 (`2`, `0.23 h`) |
| `80-90` | 1 (`7`, `0.44 h`) | - |

</details>

<details>
<summary><strong>Data Statement Summary & Speaker Code Mapping / Resumen del Data Statement y Equivalencia de Códigos</strong></summary>

- **Language / Lengua:** **Qom** (*qom l'aqtaqa*, **Guaycuruan / guaycurú** family; `ISO 639-3: tob`, `Glottocode: toba1269`), with Spanish translations (`es_Latn`) where provided.
- **Geographic & Community Scope / Alcance Geográfico:** Speakers primarily from the **Gran Chaco** region (Chaco, Formosa, Salta) and urban Qom communities in **Buenos Aires** and **Santa Fe**.
- **Varieties & Orthographies / Variedades y Ortografías:** Represents four dialectal varieties (`dapigueml'ec`, `no'olgaxanaq`, `l'añaxashec`, `tacshec`) along a geographic continuum and preserves coexisting writing conventions across communities with normalized punctuation and characters (`'` U+0027, `ỹ` U+1EF9).
- **Note / Nota:** For full linguistic background, demographic tables, and exact collection details, refer to the accompanying **Data Statement**.

### Speaker Code Mapping / Equivalencia de Códigos de Hablantes

- **EN:** The crosswalk between corpus anonymized speaker codes (`M-01..M-15`, `F-01..F-06`) and Data Statement identifiers (`RY`, `AM`, `FC`, ... in Corpus 1; `J. C. R.`, `N. C.`, ... in Corpus 2) is provided in [`speaker_id_mapping.tsv`](speaker_id_mapping.tsv) (and in the `data_statement_id` column of `speakers.tsv`).
- **ES:** La equivalencia entre los códigos anonimizados del corpus (`M-01..M-15`, `F-01..F-06`) y los identificadores del Data Statement (`RY`, `AM`, `FC`, ... en el Corpus 1; `J. C. R.`, `N. C.`, ... en el Corpus 2) se encuentra en [`speaker_id_mapping.tsv`](speaker_id_mapping.tsv) (y en la columna `data_statement_id` de `speakers.tsv`).

</details>

---

## Setup & Usage / Instalación y Uso

<details open>
<summary><strong>Quick Start (English)</strong></summary>

1. **Download the v1 deposit files from Zenodo** (after access approval) into a local directory (e.g., `./zenodo_download/`).
2. **Unpack the downloaded files:**
   ```bash
   python setup_from_zenodo.py --download-dir ./zenodo_download --output-dir .
   ```
   This creates `data/corpus1_alta/` (`audio/`, `mapping.jsonl`, `metadata.tsv`), `data/corpus2_baja/` (`audio/`, `mapping.jsonl`, `metadata.tsv`), and `data/speakers.tsv`.
3. **Verify all audio-text mappings and print corpus statistics:**
   ```bash
   python verify_mapping.py --root .
   ```
   Checks that every `audio_path` resolves inside the unpacked `data/` folder, WAV headers are readable, `qom_text` is non-empty, speaker codes are anonymized (`M-XX` / `F-XX`), and reports exact item counts and hours per corpus, speech type, and speaker.
4. **(Optional) Resample Corpus 1 (`96 kHz`) audio to `16 kHz` / `16-bit` / mono PCM WAV:**
   ```bash
   python export_to_16k.py --input-dir data/corpus1_alta/audio --output-dir data/corpus1_alta/audio_16k
   ```
   Requires `ffmpeg` (or `afconvert` on macOS).
5. **Run standalone verification tests:**
   ```bash
   python -m unittest discover -s tests
   ```

</details>

<details>
<summary><strong>Guía Rápida (Español)</strong></summary>

1. **Descargar los archivos del depósito v1 desde Zenodo** (previa aprobación de acceso) en una carpeta local (por ejemplo, `./zenodo_download/`).
2. **Descomprimir los archivos descargados:**
   ```bash
   python setup_from_zenodo.py --download-dir ./zenodo_download --output-dir .
   ```
   Este comando genera `data/corpus1_alta/` (`audio/`, `mapping.jsonl`, `metadata.tsv`), `data/corpus2_baja/` (`audio/`, `mapping.jsonl`, `metadata.tsv`) y `data/speakers.tsv`.
3. **Verificar el mapeo entre audio y texto e imprimir estadísticas:**
   ```bash
   python verify_mapping.py --root .
   ```
   Comprueba que cada ruta `audio_path` exista dentro de la carpeta `data/` descomprimida, que los encabezados WAV sean legibles, que los campos de texto en qom no estén vacíos y que los códigos de hablante estén anonimizados (`M-XX` / `F-XX`).
4. **(Opcional) Convertir el audio del Corpus 1 (`96 kHz`) a WAV PCM de `16 kHz` / `16 bits` / mono:**
   ```bash
   python export_to_16k.py --input-dir data/corpus1_alta/audio --output-dir data/corpus1_alta/audio_16k
   ```
   Requiere `ffmpeg` (o `afconvert` en macOS).
5. **Ejecutar las pruebas unitarias independientes:**
   ```bash
   python -m unittest discover -s tests
   ```

</details>

<details>
<summary><strong>Metadata Schema / Esquema (<code>mapping.jsonl</code>)</strong></summary>

Each line in `data/corpus1_alta/mapping.jsonl` and `data/corpus2_baja/mapping.jsonl` contains / Cada línea contiene:
- `utterance_id`: anonymized clip or recording ID / identificador anonimizado (`M-01_02-01`, `C2_001_M-14`).
- `corpus`: `"corpus1_alta"` or `"corpus2_baja"`.
- `quality_flags`: recording, segmentation, and `multi_speaker` metadata labels / etiquetas de grabación, segmentación y `multi_speaker`.
- `multi_speaker` (Corpus 2): boolean flag indicating recordings with more than one speaker (`true` / `false`) / indicador booleano de grabaciones con más de un hablante.
- `audio_path`: relative path to the unpacked audio file / ruta relativa al archivo de audio.
- `audio_tier`, `sample_rate_hz`, `bit_depth`, `duration_sec`: audio packaging format (`"96k"` archival `96 kHz` `16/32-bit` mono PCM WAV in Corpus 1; `"16k"` uniform `16 kHz` `16-bit` mono PCM WAV in Corpus 2), sample rate in Hz, bit depth (Corpus 1), and verified duration in seconds. / formato de empaquetado de audio (`"96k"` WAV PCM mono de `96 kHz` y `16/32 bits` en Corpus 1; `"16k"` WAV PCM mono de `16 kHz` y `16 bits` en Corpus 2), frecuencia de muestreo en Hz, profundidad de bits (Corpus 1) y duración verificada en segundos.
- `speaker_code`, `gender`: anonymized speaker code (`M-XX` / `F-XX`) and gender / código anonimizado y género.
- `campaign` (Corpus 1) / `age_group`, `dialect_variety`, `origin`, `residence`, `needs_segmentation` (Corpus 2).
- `speech_type`: `"spontaneous"`, `"conversational"`, or `"read"`.
- `qom_text`, `es_text`: Qom transcription (`'` U+0027, `ỹ` U+1EF9) and Spanish translation (`null` when absent). / Transcripción en qom (`'` U+0027, `ỹ` U+1EF9) y traducción al español (`null` cuando no está disponible).

</details>

<details>
<summary><strong>Privacy & Anonymization / Privacidad y Anonimización</strong></summary>

- **EN:** All filenames, ZIP archives, metadata tables (`metadata.tsv`, `speakers.tsv`), editorial notes, and repository docs use anonymized codes (`M-01..M-15`, `F-01..F-06`). Spoken third-party minor references were redacted to `[NOMBRE]`, while spoken self-introductions and cultural or historical references uttered on audio remain verbatim for faithful audio-text alignment.
- **ES:** Todos los nombres de archivo, archivos ZIP, tablas de metadatos (`metadata.tsv`, `speakers.tsv`), notas editoriales y documentación emplean códigos anonimizados (`M-01..M-15`, `F-01..F-06`). Las referencias habladas a menores de edad se reemplazaron por `[NOMBRE]`, mientras que las autopresentaciones y referencias culturales o históricas del propio audio se conservan fieles a la grabación.

</details>

---

## Licensing / Licencias

- **Code & Builder Scripts (this repository) / Código y scripts de construcción:**
  [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE) (`https://creativecommons.org/licenses/by/4.0/`).
- **Dataset Files (Zenodo deposit: audio, transcriptions, translations, metadata, Data Statement / Datasheet) / Datos del depósito en Zenodo:**
  **[Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)](https://creativecommons.org/licenses/by-nc-sa/4.0/)** with **access approval required upon request**.
  *(Licencia **CC BY-NC-SA 4.0** con **solicitud de aprobación de acceso requerida**.)*

---

## Acknowledgments & Disclaimer / Agradecimientos y Aviso

This work was carried out with support from **Lacuna Fund** and **Google.org**.
*(Este trabajo se realizó con el apoyo de **Lacuna Fund** y **Google.org**.)*

> *Disclaimer:* The views expressed herein do not necessarily represent those of Lacuna Fund, its Steering Committee, its funders, or Meridian Institute.

---

## Community Reciprocity Note / Nota de Reciprocidad Comunitaria (CARE, Non-Binding / No Vinculante)

- **EN:** In alignment with the **CARE Principles for Indigenous Data Governance** (*Collective Benefit, Authority to Control, Responsibility, Ethics*), we recognize the Qom community of the **Derqui neighborhood (Partido del Pilar, Buenos Aires)** and the participating Qom speakers and communities from **Chaco** and **Formosa** as the knowledge holders and co-creators of the linguistic knowledge documented in this corpus. Users granted access to the dataset are respectfully encouraged to share resulting language technologies, educational materials, and scholarly recognition with the Derqui community and Qom language-strengthening initiatives.
- **ES:** En consonancia con los principios **CARE** para la gobernanza de datos indígenas (*Beneficio Colectivo, Autoridad para Controlar, Responsabilidad y Ética*), reconocemos a la comunidad Qom del **barrio de Derqui (Partido del Pilar, Buenos Aires)** y a las comunidades y hablantes Qom participantes de **Chaco** y **Formosa** como portadores y co-creadores del conocimiento lingüístico documentado en este corpus. Invitamos de forma respetuosa y no vinculante a quienes accedan al conjunto de datos a retribuir con aplicaciones tecnológicas, materiales educativos y reconocimiento hacia la comunidad de Derqui y las iniciativas de fortalecimiento de la lengua qom.
