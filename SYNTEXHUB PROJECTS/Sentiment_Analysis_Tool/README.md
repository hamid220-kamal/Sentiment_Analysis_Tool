# 🧠 Neural Core v3.0 - Advanced Holographic Sentiment AI

A cutting-edge, 3D interactive sentiment intelligence system.

## 🌟 Major Features (Phase 3)

### 🔮 3D Holographic Interface
- **Neural Core**: An interactive 3D brain (Icosahedron) that reacts to sentiment.
- **Visual Feedback**: 
  - **Color**: Shifts from Cyan (Idle) to Green (Positive) or Red (Negative).
  - **Pulse**: Beats faster with higher confidence intensity.
  - **Rotation**: Responds to mouse movement using `Three.js`.
- **Holographic UI**: Glass-morphism, neon glows, and "Iron Man" HUD aesthetics.

### 🧠 Advanced Intelligence
- **Emotion Detection**: Goes beyond simple positive/negative. Detects:
  - 😂 Joy / Happy
  - 😡 Anger
  - 😢 Sadness
  - 😲 Surprise
  - 😨 Fear
- **Entity Resolution (NER)**: Identifies *Subject* of sentiment (People, Companies, Locations).
  - Example: "I love Google but hate Facebook" -> Google (ORG) + Facebook (ORG).

---

## 🚀 Installation & Launch

### 1. Upgrade Dependencies
```bash
pip install -r requirements_web.txt
python -m spacy download en_core_web_sm
```

### 2. Start the Neural Core (Backend)
```bash
python api.py
```

### 3. Launch Interface
Open `frontend/index.html` in your browser.

---

## 🎮 Controls

- **Mouse Move**: Rotate the Neural Core perspective.
- **Scroll**: Zoom in/out of the data void.
- **Analyze**: Type text to see the Core react in real-time.

---

## 🧪 Technology Stack
- **Frontend**: Three.js (WebGL), Vanilla JS (Modules), CSS3 (Glassmorphism).
- **Backend**: FastAPI, SpaCy (NER), Text2Emotion/NRCLex, Scikit-Learn.
- **Visualization**: Chart.js, Canvas API.

---

## ⚠️ Notes
- Ensure hardware acceleration is enabled in your browser for smooth 60fps 3D rendering.
- First run might be slightly slower as NLP models load into memory.
