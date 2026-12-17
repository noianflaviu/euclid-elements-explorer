# Euclid's Elements Explorer — Step-by-Step User Manual

## 1. Launching the Application
Activate the virtual environment and run `python main.py` (or `python3 main.py`) from the repository root.

![Master Detail Main View](screenshots/01_master_detail_main.png)

## 2. Navigating the Master View (Dependency Tree & Filters)
1. Click any node in the **Dependency Tree** (`P1`–`CN1` roots down to `I.46`) to inspect its construction in the Detail View.
2. Highlighted colors explain logical lineage: **Green** = selected proof, **Yellow** = direct prerequisites, **Blue** = transitive ancestors.
3. Use **Search** and **Category Filter** (*All*, *Postulate*, *Common*, *Prop*) or click entries in **Filtered Proofs List**.

![Dependency Tree Highlight](screenshots/02_dependency_highlight.png)

## 3. Animating Ruler-and-Compass Constructions
1. Click **Play Animation** to watch each postulate and compass sweep unfold automatically until *Q.E.D.*
2. Adjust **Delay (ms)** to control speed, or step manually with **< Prev**, **Next >**, and **Reset**.

![Square Construction I.46](screenshots/03_square_construction.png)

## 4. Customizing Base Segment AB & Exporting Proof Reports
1. Enter custom coordinates for `A.x`, `A.y`, `B.x`, `B.y` and click **Apply Base Segment AB**, or click **Tilt Preset** to verify rotation-invariance.
2. Click **Export Report** to save the proof statement, full dependency chain, and numbered steps as a `.txt` file.

![Tilted Base Segment](screenshots/04_tilted_segment.png)

## 5. Crash-Proof Input Validation
Entering invalid coordinates (non-numeric text, out-of-bounds values outside `[-5, 5]`, or degenerate points `|AB| < 0.5`) displays a clear error dialog without crashing.

![Validation Error Dialog](screenshots/05_validation_error.png)
