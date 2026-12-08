# GFF+ — Closing the Feature–Instance Loop in Dual-Space Visual Analytics

**GFF+** (*Graphs From Features Plus*) is an interactive visual analytics web application submitted to **EuroVis 2027**. It extends the original *Graphs from Features (GFF)* framework (Minghim et al., *Algorithms* 2020) into a deterministic, explainable, and multimodal dual-space analytics environment that tightly links **Feature-Space Graphs**, **Instance-Space Projections**, **Contrastive & Counterfactual Subspace XAI**, and an interactive **Multimodal Point Data Explorer**.

---

## Repository Branches

| Branch | Purpose |
| :--- | :--- |
| **`main`** | **Latest stable EuroVis 2027 release of GFF+** (default branch for reviewers and end users). |
| **`advancements`** | Active development branch used for ongoing features and future improvements. |
| **`old-gff`** | Archived legacy **GFF** version preserved with its complete commit history. |

---

## Key Capabilities

### 1. Dual-Space Feature Graphs & Live Selection
- Builds **Minimum Spanning Tree (MST)** and **Neighbor-Joining (NJ)** feature-similarity graphs using Euclidean, Manhattan, Chebychev, Cosine, or Pearson proximity paired with Pearson or Extra-Trees target relevance.
- Renders **8 coordinated layouts**: Force, Circular Bundle, Sunburst, CirclePack, Heatmap, Community, Bipartite, and UpSet.
- Supports **arbitrary Target Variable switching** on the fly (class labels, health conditions, clustering IDs, or continuous targets), live interactive threshold sliders (left color bar & XAI bar), and filter-by-name search (`attr1&&attr2`).

### 2. Deterministic Projections & Accessibility-First Visuals
- Projects selected features via **PCA** (exact full SVD), **UMAP** (deterministic seed `7`), **t-SNE**, **MDS**, **LSP**, and **Pairwise Scatterplots**, reporting reproducible **Trustworthiness**, **Continuity**, **Shepard *R***, **k-NN Fidelity**, and fast vectorized **Silhouette** scores (~30–50x faster than legacy loops).
- Includes toggleable **k-NN Fidelity Halos**, **Color-by-Fidelity** (5 crisp, solid, colorblind-safe bands separated by hue and luminance), and an accessible 10-color solid default categorical palette (`accessible10`).
- Adapts responsively to full screen across display sizes with constant-step zooming and zero layout shifting.

### 3. Explainable & Contrastive Subspace Analysis (XAI)
- Computes local/global Extra-Trees importance, permutation importance, optional **SHAP** scores, and a **SHAP similarity graph** overlay without sending dataset rows to external APIs.
- **Contrastive & Counterfactual Subspace Inspector**: Lasso any cohort (Group A vs. Rest, or `Shift` + Lasso Group B) on the projection to compute Welch *t*-tests, Cohen's *d* effect sizes, and Benjamini-Hochberg FDR *q*-values, plus Procrustes-aligned counterfactual perturbation previews.

### 4. Floating, Moveable & Resizable Multimodal Point Explorer
- Click any projected point to inspect attached **images**, **audio** (with Web Audio waveform playback), **video**, **PDFs**, or **searchable text documents** (keyword highlighting, word/line stats, inline CSV text fallback).
- If no media is attached, clicking a point displays the **original CSV instance's full feature names and values** alongside its top-8 clickable nearest neighbors.
- Supports persistent server-side media ZIP uploads (`/upload_media`) as well as strict filename matching against CSV `file` columns.

### 5. Publication Exports & Captures
- **VisPipeline Exports**: `.prj` projections (automatically preserving CSV filenames with extensions) and `.data` feature subsets (excluding NJ auxiliary nodes).
- **Full-Fit Screenshots**: Export crisp SVG or full-fit PNG captures (`getBBox()` fitted, never clipped) for individual canvases, the Contrastive Inspector, the Associated Point Files viewer, or **Screenshot All** in one combined image.

---

## Keyboard & Canvas Controls

- **`Ctrl` + Click / Lasso**: Add individual features or groups to your current feature selection (Feature Graph).
- **`Shift` + Lasso**: Remove features (left panel) or brush **Group B** for contrastive comparison (right panel).
- **Hand Button or Hold `Space` + Drag**: Smoothly pan/move either canvas without changing selection.
- **Mouse Wheel or `+` / `-` / `Reset`**: Constant-step zoom on both canvases.

---

## Quick Start

### Prerequisites
- **Python 3.11** is recommended (3.12 also supported; see [Optional XAI / ML Environment](#optional-xai--ml-environment) for 3.13 notes).
- Modern Chromium-based browser (Chrome / Edge) or Firefox.

### Clone and Run (Windows, macOS, or Linux)

```sh
git clone https://github.com/HaseebYounis1/GFFPlus.git
cd GFFPlus

# Using Conda (recommended on Windows)
conda create -n GFF python=3.11 -y
conda activate GFF

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python run.py
```

Open **`http://localhost:8000/`** (or the port printed in your terminal if `8000` is in use) and log in with:
- **Username**: `localuser`
- **Password**: `gff`

A separate MongoDB server is unnecessary: metadata is stored locally in JSON (`data/gff/localdb.json`). Stop the server anytime with **`Ctrl+C`**.

### Switching Branches

```sh
git fetch origin
git switch main           # Stable EuroVis 2027 release (default)
git switch advancements   # Active development branch
git switch old-gff        # Archived legacy GFF version
```

---

## Included Sample & Multimodal Datasets

### Classic Benchmark Datasets (`dataset/`)
- **MNIST** (`dataset/MNIST-10000-784.csv`): 10,000 handwritten digit feature vectors (784 features, target: `label`).
- **Corel Images** (`dataset/Core-1000-150.csv`): 1,000 extracted image feature vectors (150 features, target: `Category`).

### Ready-to-Load Multimodal Demo Bundles (`dataset/demo_multimodal/`)
See [`dataset/demo_multimodal/README.md`](dataset/demo_multimodal/README.md) for detailed instructions and the reusable text builder (`prepare_text_dataset.py`):
- **Images**: `mnist_120_images/` (`mnist_120.csv` + `mnist_120_media.zip`)
- **Audio**: `audio_60_sounds/` (`audio_60.csv` + `audio_60_media.zip`)
- **Text Documents**: `text_80_documents/` (`text_80.csv` + `text_80_media.zip`)

---

## Automated Verification

Run the full test suite (156 unit, JS syntax, static DOM/UI integrity, and live Tornado HTTP end-to-end tests):

```sh
python -m unittest discover -s tests -v
```

---

## Optional XAI / ML Environment

The default local XAI pipeline runs on CPU using `requirements.txt` (`scikit-learn` ExtraTrees feature & permutation importance) and writes `xai.obj` locally.

Install optional SHAP explainability support:

```sh
python -m pip install -r requirements-xai.txt
```

- **Python 3.11** provides the smoothest path for PyTorch, TensorFlow, SHAP, Captum, UMAP, and scientific packages. On Python 3.13, UMAP automatically uses a deterministic scikit-learn spectral/PCA fallback when `umap-learn`/Numba is unavailable and reports the mode in the UI.
- **NVIDIA GPU (PyTorch)** on Windows/Linux: `python -m pip install -r requirements-torch-cu128.txt`
- **NVIDIA GPU (TensorFlow)** on Linux / WSL2: `python -m pip install -r requirements-tensorflow-cuda.txt` *(native Windows TensorFlow 2.11+ is CPU-only)*.

---

## Large Datasets & Local Data Safety

- Uploading a `.csv` or `.zip` streams to disk and selects a representative working sample (up to 3,000 rows, adapted to column count) while retaining the full dataset in `data/gff/<dataset-id>/original.csv` with original row IDs preserved.
- At upload time, the last column is used as the initial target (preserving class coverage up to 100 distinct classes), and any column can be re-selected interactively afterward in the **TARGET** dropdown.
- Uploads and uncompressed ZIP contents are capped at 10 GiB (media archives at 2 GiB).
- State-changing requests use `POST` with Tornado XSRF tokens and per-dataset authorization; `localdb.json` halts writes instead of resetting if malformed. Keep backups of `data/gff/`. See [`ALGORITHM_AUDIT.md`](ALGORITHM_AUDIT.md) for algorithmic details.

---

## Citation

If you use **GFF+** or the original **GFF** framework, please cite:

- **GFF+ (EuroVis 2027 submission)**:  
  *Closing the Feature–Instance Loop in Dual-Space Visual Analytics* — EuroVis 2027 (Repository: [github.com/HaseebYounis1/GFFPlus](https://github.com/HaseebYounis1/GFFPlus)).

- **Original GFF Framework (*Algorithms*, 2020)**:
```bibtex
@Article{minghim2020gff,
  AUTHOR         = {Minghim, Rosane and Huancapaza, Liz and Artur, Erasmo and Telles, Guilherme P. and Belizario, Ivar V.},
  TITLE          = {Graphs from Features: Tree-Based Graph Layout for Feature Analysis},
  JOURNAL        = {Algorithms},
  VOLUME         = {13},
  YEAR           = {2020},
  NUMBER         = {11},
  ARTICLE-NUMBER = {302},
  URL            = {https://www.mdpi.com/1999-4893/13/11/302},
  ISSN           = {1999-4893},
  DOI            = {10.3390/a13110302}
}
```
