<div align="center">
  <h1>🌌 Holographic Thought Brain</h1>
  <p><b>A Minority-Report style, 3D interactive knowledge network managed entirely by hand gestures.</b></p>
</div>

---

## 🌟 Overview
Welcome to the Holographic Thought Brain! This open-source visualization tool takes your raw text notes (like an Obsidian vault) and turns them into an immersive, galaxy-like 3D graph in your browser. 

Using **Google MediaPipe**, it tracks your hand in real-time natively in the browser so you can rotate, zoom, and physically interact with your network without ever touching a mouse.

## ✨ Features
*   ✋ **Hand-Tracking Navigation:** Spin your thought galaxy with an open palm or zoom in by pointing and moving your hand physically closer to the webcam.
*   🧠 **3 Dynamic Topologies:** 
    *   **Distributed:** Peer-to-peer unstructured graph.
    *   **Centralized:** Hub-and-spoke orbital system locking in on core pillars.
    *   **Decentralized:** Fragmented topical clusters pushing against each other.
*   📂 **Instant Drag & Drop:** No servers, no build scripts mapped. Just double-click the HTML file and drag in your `.csv` files!
*   ⚡ **In-Browser Physics Engine:** Embedded `d3-force-3d` auto-calculates 3D coordinates on-the-fly and feeds them into the blazing fast `Three.js` renderer.

---

## 🚀 How to Use It With Your Own Notes

The app runs entirely offline inside `notes3D.html`. It only requires two simple `CSV` files to build the graph: `notes.csv` and `links.csv`.

### 1. Format your Data
You need to export your notes into two CSV files:

**`notes.csv`**
*Must contain the headers: `id`, `title`, `category`, and `isHub`.*
```csv
id,title,category,isHub
1,"My Personal Goals", 2, 1
2,"How to Win Friends", 4, 0
3,"Tech Roadmap 2026", 5, 0
```
> * **category**: A number `0-7` linking to the core coloring and cluster groupings.
> * **isHub**: `1` if this note is a central pillar, `0` if it is a regular leaf note.

**`links.csv`**
*Must contain the headers: `source`, `target`.*
```csv
source,target
1,2
1,3
```

### 2. Deploy or Run Locally
We built this so anyone, regardless of coding experience, can run it.

**Option A: Zero-Install Local Run (Drag & Drop)**
1. Double-click `notes3D.html` to open it in Chrome, Edge, or Safari.
2. Because it runs offline (`file://`), the app will display a sleek Drag-and-Drop screen.
3. Select *both* `notes.csv` and `links.csv` on your computer and drag them into the browser. 
4. The physics engine will instantly generate the 3D topology and drop you into the AR environment!

**Option B: Host it Online (GitHub Pages / Vercel)**
1. Upload `notes3D.html`, `notes.csv`, and `links.csv` to a single folder on your web host (e.g. GitHub Pages).
2. Because it's hosted online (`https://`), the HTML file will **automatically fetch** your `.csv` files.
3. The Drag-and-Drop screen vanishes instantly, providing a seamless "click-and-view" experience for your visitors!

---

## 🎩 Hand Gestures Guide

Turn on **Hand Track** mode in the top right to start your webcam. Make sure your hands are well-lit.

| Gesture | Action | Instructions |
| :--- | :--- | :--- |
| **Open Palm** `✋` | **Rotate** | Keep all fingers open and drag your hand left/right to spin the galaxy. Real-time inertia allows you to "flick" the galaxy to make it coastal spin. |
| **Point Up** `☝️` | **Zoom** | Point your index finger out (and curl your other fingers). **Move your hand physically closer to the webcam** to zoom in. Move it further back to zoom out! |

*Note: Hovering your mouse (or pointing your finger) over a specific note will highlight its immediate connections with a dynamic Additive Blending 3D glow.*

---

## 🎨 Customizing Categories
To name your own categories, open `notes3D.html` in any text editor and scroll to **Line ~229**.

```javascript
const CNAMES=["🌱 Creative & Life", "💬 Social Mastery", ...];
const CCOLS=['#f97316','#a855f7', ...];
```
Edit the `CNAMES` array to match your cluster themes! Provide matching numbers `0-7` in your `notes.csv` under the `category` column to link them properly.
