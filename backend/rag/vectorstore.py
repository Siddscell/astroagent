"""
RAG Vectorstore — Build and query a FAISS index over astrology reference notes.

Uses sentence-transformers (all-MiniLM-L6-v2) for embeddings and FAISS for
similarity search. The index is built once from .txt files in rag/notes/ and
cached to disk at rag/faiss_index/.

Usage:
    # Build index (run once or when notes change):
    python -m rag.vectorstore --build

    # Query from code:
    from rag.vectorstore import query_knowledge_base
    results = query_knowledge_base("What does Saturn in the 7th house mean?", k=3)
"""

import os
import logging
import pickle
from pathlib import Path
from typing import Optional

import numpy as np

logger = logging.getLogger(__name__)

# Paths relative to this file's directory
_RAG_DIR = Path(__file__).parent
_NOTES_DIR = _RAG_DIR / "notes"
_INDEX_DIR = _RAG_DIR / "faiss_index"
_INDEX_PATH = _INDEX_DIR / "index.faiss"
_CHUNKS_PATH = _INDEX_DIR / "chunks.pkl"

# Embedding model — small, fast, good for semantic search
_EMBED_MODEL_NAME = "all-MiniLM-L6-v2"

# Chunk configuration
_CHUNK_SIZE = 800       # characters per chunk (roughly 150-200 words)
_CHUNK_OVERLAP = 100    # overlap between chunks for context continuity

# Singleton cache for loaded index + model
_cached_index = None
_cached_chunks = None
_cached_model = None


def _chunk_text(text: str, source: str) -> list[dict]:
    """Split text into overlapping chunks, preserving paragraph boundaries."""
    chunks = []
    paragraphs = text.split("\n\n")

    current_chunk = ""
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue

        # If adding this paragraph exceeds chunk size, save current and start new
        if len(current_chunk) + len(para) > _CHUNK_SIZE and current_chunk:
            chunks.append({
                "text": current_chunk.strip(),
                "source": source,
            })
            # Keep overlap from end of current chunk
            overlap_text = current_chunk[-_CHUNK_OVERLAP:] if len(current_chunk) > _CHUNK_OVERLAP else ""
            current_chunk = overlap_text + "\n\n" + para
        else:
            current_chunk = current_chunk + "\n\n" + para if current_chunk else para

    # Don't forget the last chunk
    if current_chunk.strip():
        chunks.append({
            "text": current_chunk.strip(),
            "source": source,
        })

    return chunks


def _load_notes() -> list[dict]:
    """Load all .txt files from notes/ and chunk them."""
    all_chunks = []

    if not _NOTES_DIR.exists():
        logger.error(f"Notes directory not found: {_NOTES_DIR}")
        return []

    txt_files = sorted(_NOTES_DIR.glob("*.txt"))
    if not txt_files:
        logger.warning(f"No .txt files found in {_NOTES_DIR}")
        return []

    for filepath in txt_files:
        text = filepath.read_text(encoding="utf-8")
        source = filepath.name
        chunks = _chunk_text(text, source)
        all_chunks.extend(chunks)
        logger.info(f"  Loaded {filepath.name}: {len(chunks)} chunks")

    logger.info(f"Total chunks: {len(all_chunks)} from {len(txt_files)} files")
    return all_chunks


def _get_embedding_model():
    """Load the sentence-transformers model (cached singleton)."""
    global _cached_model
    if _cached_model is None:
        from sentence_transformers import SentenceTransformer
        logger.info(f"Loading embedding model: {_EMBED_MODEL_NAME}")
        _cached_model = SentenceTransformer(_EMBED_MODEL_NAME)
    return _cached_model


def build_index() -> None:
    """Build the FAISS index from notes/ text files and save to disk."""
    import faiss

    logger.info("Building FAISS index from notes...")

    # Load and chunk all notes
    chunks = _load_notes()
    if not chunks:
        raise ValueError("No chunks to index. Check that rag/notes/ contains .txt files.")

    # Generate embeddings
    model = _get_embedding_model()
    texts = [c["text"] for c in chunks]
    logger.info(f"Encoding {len(texts)} chunks...")
    embeddings = model.encode(texts, show_progress_bar=True, normalize_embeddings=True)
    embeddings = np.array(embeddings, dtype=np.float32)

    # Build FAISS index (inner product on normalized vectors = cosine similarity)
    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings)

    # Save to disk
    _INDEX_DIR.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(_INDEX_PATH))
    with open(_CHUNKS_PATH, "wb") as f:
        pickle.dump(chunks, f)

    logger.info(f"Index saved: {len(chunks)} chunks, dim={dim}")
    logger.info(f"  Index file: {_INDEX_PATH}")
    logger.info(f"  Chunks file: {_CHUNKS_PATH}")


def _load_index():
    """Load the FAISS index and chunks from disk (cached singleton)."""
    global _cached_index, _cached_chunks
    import faiss

    if _cached_index is None:
        if not _INDEX_PATH.exists() or not _CHUNKS_PATH.exists():
            raise FileNotFoundError(
                f"FAISS index not found at {_INDEX_DIR}. "
                "Run 'python -m rag.vectorstore --build' to build it."
            )
        _cached_index = faiss.read_index(str(_INDEX_PATH))
        with open(_CHUNKS_PATH, "rb") as f:
            _cached_chunks = pickle.load(f)
        logger.info(f"Loaded FAISS index: {_cached_index.ntotal} vectors")

    return _cached_index, _cached_chunks


def query_knowledge_base(query: str, k: int = 3) -> list[dict]:
    """
    Query the knowledge base for relevant astrology information.

    Args:
        query: Natural language question about astrology.
        k: Number of results to return (default 3).

    Returns:
        List of dicts with 'text', 'source', and 'score' keys.
    """
    index, chunks = _load_index()
    model = _get_embedding_model()

    # Encode query
    query_embedding = model.encode([query], normalize_embeddings=True)
    query_embedding = np.array(query_embedding, dtype=np.float32)

    # Search
    scores, indices = index.search(query_embedding, min(k, len(chunks)))

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx < 0:  # FAISS returns -1 for missing results
            continue
        chunk = chunks[idx]
        results.append({
            "text": chunk["text"],
            "source": chunk["source"],
            "score": round(float(score), 4),
        })

    return results


def reset_cache() -> None:
    """Clear the in-memory cache (useful for testing)."""
    global _cached_index, _cached_chunks, _cached_model
    _cached_index = None
    _cached_chunks = None
    _cached_model = None


if __name__ == "__main__":
    import argparse
    import sys

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    parser = argparse.ArgumentParser(description="AstroAgent RAG Vectorstore")
    parser.add_argument("--build", action="store_true", help="Build the FAISS index from notes/")
    parser.add_argument("--query", type=str, help="Test query against the index")
    args = parser.parse_args()

    if args.build:
        build_index()
        print("\nIndex built successfully!")

        # Quick self-test
        test_queries = [
            "What does the Sun in Leo mean?",
            "Tell me about the 7th house",
            "What is a Saturn return?",
        ]
        print("\n--- Self-test queries ---")
        for q in test_queries:
            results = query_knowledge_base(q, k=2)
            print(f"\nQ: {q}")
            for r in results:
                print(f"  [{r['score']:.3f}] {r['source']}: {r['text'][:80]}...")

    elif args.query:
        results = query_knowledge_base(args.query, k=3)
        print(f"\nQuery: {args.query}\n")
        for i, r in enumerate(results, 1):
            print(f"Result {i} (score: {r['score']:.4f}, source: {r['source']}):")
            print(f"  {r['text'][:200]}...")
            print()

    else:
        parser.print_help()
