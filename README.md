# Euclid's Elements Explorer (Book I — Master / Detail)

Interactive **Master/Detail desktop application** exploring the axiomatic dependency tree of **Euclid's Elements (Book I)** alongside animated step-by-step ruler-and-compass constructions, built from scratch in Python 3 using a **3-tier layered architecture**.

## Key Features
- **Custom Mathematics Framework (`src/maths_framework/`):** built from scratch with strict validation and **100% unit test coverage** (`Point2D`, `Line2D`, `Circle2D` with exact intersections, plus `ProofNode` & `DependencyGraph` DAG with cycle prevention and topological levels).
- **Construction & Validation Services (`src/services/`):** exact straightedge-and-compass builders for 12 foundational Book I entries (`P1`, `P2`, `P3`, `CN1`, `I.1`, `I.2`, `I.3`, `I.9`, `I.10`, `I.11`, `I.12`, `I.46`), Master/Detail state service, report export, and crash-proof coordinate validation (**100% coverage**).
- **Interactive Master/Detail GUI (`src/gui/`):** clickable layered DAG dependency tree (Master View) paired with an animated 2D Euclidean canvas (Detail View), keyword/category filtering, customizable base segment `AB`, and text report export.

## Architecture (3-Tier Layered)
~~~text
src/
├── maths_framework/   # Tier 1: Point2D, Line2D, Circle2D, DependencyGraph
├── services/          # Tier 2: ConstructionValidator, Book I Builders, EuclidExplorerService
└── gui/               # Tier 3: Master/Detail Tkinter UI, DependencyTreeRenderer, GeometryCanvasRenderer
~~~

## Installation & Quick Start
1. Clone the repository:
~~~bash
git clone https://github.com/noianflaviu/euclid-elements-explorer.git
cd euclid-elements-explorer
~~~
2. Create a virtual environment and install dependencies (macOS / Linux):
~~~bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
~~~
   Or on Windows (PowerShell):
~~~powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
~~~
3. Launch the application:
~~~bash
python main.py
~~~

## Tests & Coverage (100%)
~~~bash
pytest --cov=src/maths_framework --cov=src/services --cov-report=term-missing --cov-report=html:docs/coverage_report
~~~
- Summary table: [`docs/coverage_summary.txt`](docs/coverage_summary.txt)
- Full HTML coverage report: `docs/coverage_report/index.html`

## Documentation & User Manual
- Auto-generated API docs: `docs/api/index.html` (generated with `pdoc src -o docs/api`)
- Step-by-step User Manual: [`docs/USER_MANUAL.md`](docs/USER_MANUAL.md)
