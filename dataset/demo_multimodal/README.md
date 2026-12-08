# GFF+ Multimodal Demo Datasets & Text Builder

This folder contains ready-to-load **image**, **audio**, and **text** datasets for the **GFF+ Point Data Explorer**, along with a generic CLI builder to convert any custom text corpus into a GFF+ dataset.

---

## Included Demo Bundles

| Modality | Folder | CSV File | Media Archive | Samples | Features & Target |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Images** | `mnist_120_images/` | `mnist_120.csv` | `mnist_120_media.zip` | 120 digits (`0`–`9`) | Pixel/spatial descriptors + `Category` |
| **Audio** | `audio_60_sounds/` | `audio_60.csv` | `audio_60_media.zip` | 60 WAV clips (3 classes) | Spectral/acoustic features + `Category` |
| **Text** | `text_80_documents/` | `text_80.csv` | `text_80_media.zip` | 80 documents (4 topics) | 10 stylometric + 24 TF-IDF features, `style_tone`, `Category` |

---

## How to Load in GFF+

1. Start GFF+ (`python run.py`) and upload any of the CSV files above (`mnist_120.csv`, `audio_60.csv`, or `text_80.csv`).
2. Select features (or adjust the left threshold bar) and execute the **Projection** (right panel).
3. Click the **Upload Media ZIP** button (yellow archive icon in the right panel toolbar) and select the matching `*_media.zip` file—or load the `media/` subfolder directly via the folder button.
4. Click any projected point to open its floating, movable, resizable **Point Data Viewer**:
   - **Images**: Zoomable image preview + nearest projected neighbors.
   - **Audio**: Real-time Web Audio API waveform visualization + audio playback.
   - **Text**: Formatted document reader with keyword highlighting search, word/line/char counts, and word-wrap toggle.

---

## Generic Text Dataset Builder (`prepare_text_dataset.py`)

Convert **any** custom folder of documents or **any** CSV containing a text column into a GFF+-compatible CSV (10 stylometric + *K* TF-IDF features, `file` column, and `Category`) plus matching `_media.zip`:

### Option 1: From a Folder of `.txt` / `.md` / `.json` Files
*(Subfolder names automatically become `Category` labels)*

```sh
python dataset/demo_multimodal/prepare_text_dataset.py \
    --input-dir path/to/your_docs \
    --output-dir path/to/output_bundle \
    --name my_text_dataset
```

### Option 2: From Any CSV with a Text Column

```sh
python dataset/demo_multimodal/prepare_text_dataset.py \
    --input-csv path/to/reviews.csv \
    --text-col review_text \
    --label-col sentiment \
    --output-dir path/to/output_bundle \
    --name reviews_gff
```

### Option 3: Regenerate the Built-in 80-Document Demo Corpus

```sh
python dataset/demo_multimodal/prepare_text_dataset.py
```
