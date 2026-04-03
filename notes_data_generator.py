"""
Topologies of Thoughts — Note Embedding Pipeline
=================================================
Converts your personal notes into 3D node + edge data
for the three topologies: centralized, decentralized, distributed.

INSTALL:
    pip install sentence-transformers numpy pandas scikit-learn

USAGE:
    Option A — put your notes in a notes/ folder (one .txt or .md per note)
    Option B — edit the SAMPLE_NOTES list below directly
    Then run: python notes_data_generator.py
    Outputs: nodes_3d.csv and edges_3d.csv
"""

import os
import glob
import numpy as np
import pandas as pd
from pathlib import Path


# ===========================================================
# YOUR NOTES — edit this list or use load_notes() below
# ===========================================================

SAMPLE_NOTES = [
    "Flow states: total absorption where time disappears and effort feels effortless",
    "Metaphors are not just decoration — they structure how we think about concepts",
    "The blank page problem: starting is the hardest part, momentum compounds after",
    "Constraints don't limit creativity, they focus it into unexpected directions",
    "Note-taking is thinking, not just recording — writing forces clarity",
    "Spaced repetition exploits the forgetting curve to maximize long-term retention",
    "Teaching something to others forces you to understand it at a deeper level",
    "Deep work requires eliminating distraction entirely, not just reducing it",
    "Feedback loops are everywhere: ecosystems, economies, bodies, and software",
    "Emergence: complex and surprising behavior arising from simple, local rules",
    "Consciousness might be what information processing feels like from the inside",
    "The self is a narrative we construct and revise, not a fixed thing we discover",
    "Language shapes thought — different languages literally carve reality differently",
    "Embodied cognition: thinking isn't confined to the brain but involves the whole body",
    "Evolution is an algorithm: variation, selection, and reproduction over time",
    "Entropy always increases — order is temporary, local, and energetically costly",
    "Patterns in nature: Fibonacci spirals, fractals, and self-similarity at every scale",
    "Systems thinking: understanding feedback, delays, and unintended consequences",
    "Second-order effects: always ask what are the consequences of the consequences",
    "The edge of chaos: where the most interesting complexity and adaptation lives",
    "Art as communication: the work is only half — the viewer completes the meaning",
    "Identity over time: in what sense are you the same person you were ten years ago?",
    "Network effects make platforms more valuable as more people join them",
    "Automation doesn't eliminate meaning — it shifts what humans find meaningful",
    "Deliberate practice: not just repetition but focused work on the hard parts",
    "Building habits means automating the decision so willpower isn't required",
    "The mathematics of beauty: symmetry, proportion, and why they feel good",
    "Scale and self-similarity: zoom in or out and the pattern repeats",
    "Managing attention is the core skill of the modern era",
    "Free will vs determinism: can both be true at different levels of description?",
]


# ===========================================================
# STEP 1: LOAD NOTES FROM FILES (optional)
# ===========================================================

def load_notes_from_folder(folder="notes", max_notes=200):
    """
    Load notes from a folder of .txt or .md files.
    Each file = one note. Filename becomes the label.
    """
    paths = sorted(
        glob.glob(f"{folder}/*.txt") + glob.glob(f"{folder}/*.md")
    )[:max_notes]

    notes, labels = [], []
    for path in paths:
        text = Path(path).read_text(encoding="utf-8").strip()
        if text:
            notes.append(text)
            labels.append(Path(path).stem.replace("-", " ").replace("_", " "))

    print(f"Loaded {len(notes)} notes from {folder}/")
    return notes, labels


# ===========================================================
# STEP 2: GENERATE EMBEDDINGS
# ===========================================================

def get_embeddings(notes):
    """
    Generate sentence embeddings using a local model.
    First run downloads ~90 MB. No API key needed.
    Model: all-MiniLM-L6-v2 (fast, good quality, 384 dimensions)
    """
    from sentence_transformers import SentenceTransformer

    print("Loading embedding model...")
    model = SentenceTransformer("all-MiniLM-L6-v2")

    print(f"Embedding {len(notes)} notes...")
    embeddings = model.encode(notes, normalize_embeddings=True, show_progress_bar=True)
    print(f"Embeddings shape: {embeddings.shape}")
    return embeddings


def get_embeddings_openai(notes, api_key):
    """
    Alternative: use OpenAI embeddings API.
    Requires: pip install openai
    Get a key at: platform.openai.com
    """
    from openai import OpenAI
    client = OpenAI(api_key=api_key)

    print(f"Fetching OpenAI embeddings for {len(notes)} notes...")
    response = client.embeddings.create(input=notes, model="text-embedding-3-small")
    emb = np.array([e.embedding for e in response.data])
    norms = np.linalg.norm(emb, axis=1, keepdims=True)
    return emb / norms


# ===========================================================
# STEP 3: CLUSTER NOTES INTO TOPICS
# ===========================================================

def cluster_notes(embeddings, n_clusters=5):
    """
    Group notes into semantic clusters using K-Means.
    Adjust n_clusters based on how many topics your notes cover.
    """
    from sklearn.cluster import KMeans

    n_clusters = max(2, min(n_clusters, len(embeddings) // 3))
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = kmeans.fit_predict(embeddings)

    print(f"\nClustered into {n_clusters} groups:")
    for c in range(n_clusters):
        count = int((labels == c).sum())
        print(f"  Cluster {c}: {count} notes")

    return labels, n_clusters


# ===========================================================
# STEP 4: FIND THE CENTRAL NODE
# ===========================================================

def find_central_node(embeddings):
    """
    Find the note most semantically connected to all others.
    This becomes the hub in the centralized topology.
    """
    sim_matrix = embeddings @ embeddings.T
    total_sim = sim_matrix.sum(axis=1)
    central = int(np.argmax(total_sim))
    print(f"\nCentral node: #{central}")
    return central


# ===========================================================
# STEP 5: FIBONACCI SPHERE HELPER
# ===========================================================

def fibonacci_sphere(n, radius=1.0):
    """Distribute n points evenly on a sphere surface."""
    golden = np.pi * (3 - np.sqrt(5))
    indices = np.arange(n, dtype=float)
    y = 1 - (indices / (n - 1)) * 2 if n > 1 else np.zeros(1)
    r = np.sqrt(np.maximum(0.0, 1 - y ** 2))
    theta = golden * indices
    x = np.cos(theta) * r * radius
    z = np.sin(theta) * r * radius
    return np.column_stack([x, y * radius, z])


# ===========================================================
# STEP 6: COMPUTE 3D POSITIONS FOR EACH TOPOLOGY
# ===========================================================

def centralized_positions(n_nodes, central_idx, radius=5.5):
    """
    Centralized: hub at the origin, all other notes radiate
    outward on a sphere. Answers: what unifies your thinking?
    """
    pos = np.zeros((n_nodes, 3))
    sphere = fibonacci_sphere(n_nodes - 1, radius)
    k = 0
    for i in range(n_nodes):
        if i != central_idx:
            pos[i] = sphere[k]
            k += 1
    # Hub stays at (0, 0, 0)
    return pos


def decentralized_positions(cluster_labels, n_clusters, cluster_r=4.0, node_r=1.5):
    """
    Decentralized: topic clusters arranged on a Fibonacci sphere.
    Each cluster's notes orbit their local center.
    Answers: what are my major themes?
    """
    n_nodes = len(cluster_labels)
    pos = np.zeros((n_nodes, 3))
    centers = fibonacci_sphere(n_clusters, cluster_r)

    for c in range(n_clusters):
        members = np.where(cluster_labels == c)[0]
        if len(members) == 0:
            continue
        sub = fibonacci_sphere(len(members), node_r)
        for i, node_idx in enumerate(members):
            pos[node_idx] = centers[c] + sub[i]

    return pos


def distributed_positions(n_nodes, radius=6.0):
    """
    Distributed: all notes evenly spread on a sphere, no hierarchy.
    Connections are purely by semantic nearest neighbors.
    Answers: how do ideas actually connect when no structure is imposed?
    """
    return fibonacci_sphere(n_nodes, radius)


# ===========================================================
# STEP 7: GENERATE EDGES
# ===========================================================

def generate_edges(embeddings, cluster_labels, n_intra=3, n_cross=30):
    """
    Build edges based on semantic similarity:
    - Intra-cluster: each note connects to its nearest neighbors in the same cluster
    - Cross-cluster: highest-similarity pairs that bridge different clusters
    """
    n = len(embeddings)
    sim = embeddings @ embeddings.T
    np.fill_diagonal(sim, -1.0)

    edges = set()

    # Within-cluster nearest neighbors
    for i in range(n):
        same = np.where(cluster_labels == cluster_labels[i])[0]
        same = same[same != i]
        if len(same) > 0:
            k = min(n_intra, len(same))
            top = same[np.argsort(-sim[i, same])[:k]]
            for j in top:
                edges.add((min(i, j), max(i, j)))

    # Cross-cluster: find top similar pairs across clusters
    cross = []
    for i in range(n):
        for j in range(i + 1, n):
            if cluster_labels[i] != cluster_labels[j]:
                cross.append((sim[i, j], i, j))
    cross.sort(reverse=True)
    for _, i, j in cross[:n_cross]:
        edges.add((i, j))

    print(f"Generated {len(edges)} edges "
          f"({len(edges) - min(n_cross, len(cross))} intra-cluster + "
          f"{min(n_cross, len(cross))} cross-cluster)")
    return list(edges)


# ===========================================================
# STEP 8: EXPORT CSVs
# ===========================================================

def export_csvs(notes, labels, cluster_labels,
                pos_cent, pos_decent, pos_dist, edges, output_dir="."):
    os.makedirs(output_dir, exist_ok=True)

    # Build short labels from filenames or note text
    short = []
    for note, label in zip(notes, labels):
        if label:
            short.append(label)
        else:
            truncated = note[:55].rsplit(" ", 1)[0]
            short.append(truncated + ("..." if len(note) > 55 else ""))

    nodes_df = pd.DataFrame({
        "id":             range(len(notes)),
        "label":          short,
        "note":           notes,
        "cluster":        cluster_labels,
        "x_centralized":  pos_cent[:, 0],
        "y_centralized":  pos_cent[:, 1],
        "z_centralized":  pos_cent[:, 2],
        "x_decentralized": pos_decent[:, 0],
        "y_decentralized": pos_decent[:, 1],
        "z_decentralized": pos_decent[:, 2],
        "x_distributed":  pos_dist[:, 0],
        "y_distributed":  pos_dist[:, 1],
        "z_distributed":  pos_dist[:, 2],
    })

    edges_df = pd.DataFrame(edges, columns=["source", "target"])

    n_path = os.path.join(output_dir, "nodes_3d.csv")
    e_path = os.path.join(output_dir, "edges_3d.csv")
    nodes_df.to_csv(n_path, index=False)
    edges_df.to_csv(e_path, index=False)

    print(f"\nSaved:")
    print(f"  {n_path}  ({len(notes)} nodes)")
    print(f"  {e_path}  ({len(edges)} edges)")
    return nodes_df, edges_df


# ===========================================================
# MAIN
# ===========================================================

if __name__ == "__main__":

    # ---- Choose your note source --------------------------------
    # Option A: load from a folder
    # notes, labels = load_notes_from_folder("notes/")

    # Option B: use the sample notes above (edit SAMPLE_NOTES)
    notes = SAMPLE_NOTES
    labels = [None] * len(notes)
    # -------------------------------------------------------------

    if len(notes) < 5:
        raise ValueError("You need at least 5 notes for meaningful results.")

    print(f"Processing {len(notes)} notes...\n")

    # Embed
    embeddings = get_embeddings(notes)

    # Cluster — tweak n_clusters to match your note collection
    n_clusters = min(5, max(2, len(notes) // 5))
    cluster_labels, n_clusters = cluster_notes(embeddings, n_clusters)

    # Find hub
    central = find_central_node(embeddings)

    # Compute positions
    print("\nComputing 3D positions...")
    pos_cent   = centralized_positions(len(notes), central)
    pos_decent = decentralized_positions(cluster_labels, n_clusters)
    pos_dist   = distributed_positions(len(notes))

    # Edges
    print("Generating edges...")
    edges = generate_edges(embeddings, cluster_labels)

    # Export
    export_csvs(notes, labels, cluster_labels,
                pos_cent, pos_decent, pos_dist, edges)

    print("\nDone! Load nodes_3d.csv and edges_3d.csv into the 3D visualizer.")
