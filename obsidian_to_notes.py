"""
Obsidian → Topologies of Thoughts
===================================
Point this at your Obsidian vault folder and it will:
  1. Parse all .md files (handles frontmatter, wikilinks, tags, code blocks)
  2. Embed each note using a free local model
  3. Cluster them into topics
  4. Compute 3D positions for all 3 topologies
  5. Export nodes_3d.csv + edges_3d.csv

INSTALL:
    pip install sentence-transformers numpy pandas scikit-learn

RUN:
    python obsidian_to_thoughts.py --vault "/path/to/your/vault"

    Example (Mac):   --vault "/Users/yourname/Documents/MyVault"
    Example (Win):   --vault "C:/Users/yourname/Documents/MyVault"
"""

import os
import re
import glob
import argparse
import numpy as np
import pandas as pd
from pathlib import Path


# ===========================================================
# SETTINGS — tweak these to your vault
# ===========================================================

# Folders inside your vault to skip (templates, attachments, etc.)
SKIP_FOLDERS = {
    "templates", "template", "_templates",
    "attachments", "assets", "images", "media",
    ".obsidian", ".trash", "archive", "_archive",
}

# Only include notes with at least this many words of real content
MIN_WORDS = 15

# Max notes to process (set to None for all)
MAX_NOTES = 300

# Number of topic clusters (auto-set below, or override here)
N_CLUSTERS = None   # None = auto-detect from vault size


# ===========================================================
# STEP 1: OBSIDIAN MARKDOWN PARSER
# ===========================================================

def strip_frontmatter(text):
    """Remove YAML frontmatter block (--- ... ---)"""
    if text.startswith("---"):
        end = text.find("---", 3)
        if end != -1:
            return text[end + 3:].strip()
    return text

def strip_wikilinks(text):
    """
    Convert [[Note Title]] → Note Title
    Convert [[Note Title|Alias]] → Alias
    """
    text = re.sub(r'\[\[([^\]|]+)\|([^\]]+)\]\]', r'\2', text)   # [[link|alias]]
    text = re.sub(r'\[\[([^\]]+)\]\]', r'\1', text)               # [[link]]
    return text

def strip_markdown(text):
    """Remove markdown syntax, leaving readable plain text."""
    text = re.sub(r'```[\s\S]*?```', '', text)          # fenced code blocks
    text = re.sub(r'`[^`]+`', '', text)                 # inline code
    text = re.sub(r'!\[.*?\]\(.*?\)', '', text)         # image embeds
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)  # [text](url)
    text = re.sub(r'^#{1,6}\s+', '', text, flags=re.MULTILINE)  # headings
    text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)     # bold
    text = re.sub(r'\*([^*]+)\*', r'\1', text)          # italic
    text = re.sub(r'__([^_]+)__', r'\1', text)
    text = re.sub(r'_([^_]+)_', r'\1', text)
    text = re.sub(r'^[-*+]\s+', '', text, flags=re.MULTILINE)  # bullets
    text = re.sub(r'^\d+\.\s+', '', text, flags=re.MULTILINE)  # numbered lists
    text = re.sub(r'^>\s*', '', text, flags=re.MULTILINE)       # blockquotes
    text = re.sub(r'#+\s', '', text)
    text = re.sub(r'---+', '', text)                    # horizontal rules
    text = re.sub(r'#\w+', '', text)                    # hashtags (#tag)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def extract_title(path, frontmatter_text):
    """Get the best title: frontmatter title > filename."""
    title_match = re.search(r'^title:\s*["\']?(.+?)["\']?\s*$',
                            frontmatter_text, re.MULTILINE | re.IGNORECASE)
    if title_match:
        return title_match.group(1).strip()
    return Path(path).stem.replace("-", " ").replace("_", " ")

def extract_tags(frontmatter_text, body_text):
    """Collect tags from frontmatter and inline #tags."""
    tags = []
    # YAML tags: field (list or inline)
    tag_block = re.search(r'^tags?:\s*(.+?)(?=\n\w|\Z)',
                          frontmatter_text, re.MULTILINE | re.DOTALL)
    if tag_block:
        raw = tag_block.group(1)
        tags += re.findall(r'[\w/-]+', raw)
    # Inline #tags in body
    tags += re.findall(r'#([\w/-]+)', body_text)
    return list(set(t.lower() for t in tags if len(t) > 1))

def parse_note(path):
    """
    Parse a single Obsidian .md file.
    Returns dict with title, content (clean text), tags, word_count.
    Returns None if the note is too short or should be skipped.
    """
    try:
        raw = Path(path).read_text(encoding="utf-8").strip()
    except Exception:
        return None

    # Extract frontmatter separately for title/tags
    fm = ""
    if raw.startswith("---"):
        end = raw.find("---", 3)
        if end != -1:
            fm = raw[3:end]

    body = strip_frontmatter(raw)
    body = strip_wikilinks(body)
    clean = strip_markdown(body)

    words = len(clean.split())
    if words < MIN_WORDS:
        return None

    title = extract_title(path, fm)
    tags  = extract_tags(fm, body)

    # Truncate very long notes — the embedding model has a token limit
    words_list = clean.split()
    if len(words_list) > 400:
        clean = " ".join(words_list[:400])

    return {
        "path":       str(path),
        "title":      title,
        "content":    clean,
        "tags":       tags,
        "word_count": words,
    }


# ===========================================================
# STEP 2: SCAN VAULT
# ===========================================================

def load_vault(vault_path):
    vault = Path(vault_path).expanduser().resolve()
    if not vault.exists():
        raise FileNotFoundError(f"Vault not found: {vault}")

    print(f"Scanning vault: {vault}")

    all_md = []
    for p in sorted(vault.rglob("*.md")):
        # Skip hidden folders and SKIP_FOLDERS
        parts = set(p.parts)
        skip = False
        for part in p.relative_to(vault).parts[:-1]:
            if part.lower() in SKIP_FOLDERS or part.startswith("."):
                skip = True
                break
        if not skip:
            all_md.append(p)

    print(f"Found {len(all_md)} .md files")

    notes = []
    skipped = 0
    for p in all_md:
        parsed = parse_note(p)
        if parsed:
            notes.append(parsed)
        else:
            skipped += 1
        if MAX_NOTES and len(notes) >= MAX_NOTES:
            break

    print(f"Loaded {len(notes)} notes  |  Skipped {skipped} (too short or unreadable)")
    return notes


# ===========================================================
# STEP 3: EMBED
# ===========================================================

def embed_notes(notes):
    from sentence_transformers import SentenceTransformer
    print("\nLoading embedding model (downloads ~90 MB on first run)...")
    model = SentenceTransformer("all-MiniLM-L6-v2")
    texts = [n["content"] for n in notes]
    print(f"Embedding {len(texts)} notes...")
    emb = model.encode(texts, normalize_embeddings=True, show_progress_bar=True)
    return emb


# ===========================================================
# STEP 4: CLUSTER
# ===========================================================

def cluster(embeddings, n_notes):
    from sklearn.cluster import KMeans
    global N_CLUSTERS
    if N_CLUSTERS is None:
        # Heuristic: one cluster per ~8-10 notes, between 3 and 10
        N_CLUSTERS = max(3, min(10, n_notes // 8))

    k = KMeans(n_clusters=N_CLUSTERS, random_state=42, n_init=10)
    labels = k.fit_predict(embeddings)

    print(f"\nClustered into {N_CLUSTERS} topic groups:")
    for c in range(N_CLUSTERS):
        count = int((labels == c).sum())
        print(f"  Group {c}: {count} notes")
    return labels, N_CLUSTERS


# ===========================================================
# STEP 5: FIND HUB
# ===========================================================

def find_hub(embeddings):
    sim = embeddings @ embeddings.T
    hub = int(sim.sum(axis=1).argmax())
    return hub


# ===========================================================
# STEP 6: 3D POSITIONS
# ===========================================================

def fib_sphere(n, r=1.0):
    g = np.pi * (3 - np.sqrt(5))
    i = np.arange(n, dtype=float)
    y = (1 - (i / (n - 1)) * 2) if n > 1 else np.zeros(1)
    rd = np.sqrt(np.maximum(0, 1 - y ** 2))
    t = g * i
    return np.column_stack([np.cos(t) * rd * r, y * r, np.sin(t) * rd * r])

def pos_centralized(n, hub, r=5.5):
    pos = np.zeros((n, 3))
    pts = fib_sphere(n - 1, r)
    k = 0
    for i in range(n):
        if i != hub:
            pos[i] = pts[k]; k += 1
    return pos

def pos_decentralized(cluster_labels, n_clusters, cr=4.0, nr=1.5):
    n = len(cluster_labels)
    pos = np.zeros((n, 3))
    centers = fib_sphere(n_clusters, cr)
    for c in range(n_clusters):
        members = np.where(cluster_labels == c)[0]
        if len(members) == 0: continue
        sub = fib_sphere(len(members), nr)
        for i, idx in enumerate(members):
            pos[idx] = centers[c] + sub[i]
    return pos

def pos_distributed(n, r=6.0):
    return fib_sphere(n, r)


# ===========================================================
# STEP 7: EDGES
# ===========================================================

def make_edges(embeddings, cluster_labels, n_intra=3, n_cross=40):
    n = len(embeddings)
    sim = embeddings @ embeddings.T
    np.fill_diagonal(sim, -1.0)
    edges = set()

    for i in range(n):
        same = np.where(cluster_labels == cluster_labels[i])[0]
        same = same[same != i]
        if len(same):
            top = same[np.argsort(-sim[i, same])[:min(n_intra, len(same))]]
            for j in top:
                edges.add((min(i,j), max(i,j)))

    cross = sorted([
        (sim[i,j], i, j) for i in range(n) for j in range(i+1,n)
        if cluster_labels[i] != cluster_labels[j]
    ], reverse=True)
    for _, i, j in cross[:n_cross]:
        edges.add((i,j))

    print(f"Generated {len(edges)} edges")
    return list(edges)


# ===========================================================
# STEP 8: EXPORT
# ===========================================================

def export(notes, cluster_labels, hub,
           pc, pd_, pdist, edges, out_dir="."):

    os.makedirs(out_dir, exist_ok=True)

    nodes_df = pd.DataFrame({
        "id":               range(len(notes)),
        "label":            [n["title"] for n in notes],
        "content":          [n["content"][:200] + "..." if len(n["content"]) > 200 else n["content"] for n in notes],
        "tags":             [",".join(n["tags"]) for n in notes],
        "cluster":          cluster_labels,
        "is_hub":           [1 if i == hub else 0 for i in range(len(notes))],
        "word_count":       [n["word_count"] for n in notes],
        "x_centralized":   pc[:, 0],   "y_centralized":   pc[:, 1],   "z_centralized":   pc[:, 2],
        "x_decentralized": pd_[:, 0],  "y_decentralized": pd_[:, 1],  "z_decentralized": pd_[:, 2],
        "x_distributed":   pdist[:,0], "y_distributed":   pdist[:,1], "z_distributed":   pdist[:,2],
    })

    edges_df = pd.DataFrame(edges, columns=["source", "target"])

    np_path = os.path.join(out_dir, "nodes_3d.csv")
    ep_path = os.path.join(out_dir, "edges_3d.csv")
    nodes_df.to_csv(np_path, index=False)
    edges_df.to_csv(ep_path, index=False)

    print(f"\nExported:")
    print(f"  {np_path}  ({len(notes)} nodes)")
    print(f"  {ep_path}  ({len(edges)} edges)")

    print(f"\nHub note (center of your thinking): '{notes[hub]['title']}'")
    print(f"\nTop 5 most connected notes:")
    src_counts = pd.Series([e[0] for e in edges] + [e[1] for e in edges]).value_counts()
    for idx, count in src_counts.head(5).items():
        print(f"  [{count} connections] {notes[idx]['title']}")


# ===========================================================
# MAIN
# ===========================================================

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Obsidian → Topologies of Thoughts")
    parser.add_argument(
        "--vault", required=True,
        help='Path to your Obsidian vault folder. E.g. --vault "/Users/you/Documents/MyVault"'
    )
    parser.add_argument(
        "--out", default=".",
        help="Output folder for CSVs (default: current directory)"
    )
    parser.add_argument(
        "--clusters", type=int, default=None,
        help="Number of topic clusters (default: auto-detect)"
    )
    args = parser.parse_args()

    if args.clusters:
        N_CLUSTERS = args.clusters

    # Run pipeline
    notes      = load_vault(args.vault)

    if len(notes) < 5:
        print("Not enough notes found. Check your vault path and MIN_WORDS setting.")
        exit(1)

    embeddings             = embed_notes(notes)
    cluster_labels, n_cl   = cluster(embeddings, len(notes))
    hub                    = find_hub(embeddings)
    pc                     = pos_centralized(len(notes), hub)
    pdec                   = pos_decentralized(cluster_labels, n_cl)
    pdist                  = pos_distributed(len(notes))
    edges                  = make_edges(embeddings, cluster_labels)

    export(notes, cluster_labels, hub, pc, pdec, pdist, edges, args.out)

    print("\nAll done! Load the CSVs into the 3D visualizer.")
