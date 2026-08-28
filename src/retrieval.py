"""
Knowledge Base Retrieval Engine for Zycus AI Support Agent.
Implements a fast, deterministic BM25 Okapi ranker over the Zycus Markdown
documentation repository, indexing both whole documents and granular sections.
"""
import re
import math
from typing import List, Dict, Any, Optional
from src.data_loader import load_knowledge_base, KnowledgeBaseDoc
from src.config import TOP_K_KB_DOCS, BM25_K1, BM25_B


def tokenize(text: str) -> List[str]:
    """
    Tokenize text into lowercase alphanumeric tokens, preserving error codes
    and hyphenated identifiers (e.g. 'sso-err-101', 'dbp-etl-101', 'aes-256').
    """
    if not text:
        return []
    # Match words and hyphenated technical codes
    raw_tokens = re.findall(r'[a-zA-Z0-9]+(?:[-_][a-zA-Z0-9]+)*', text.lower())
    
    # Common English stopwords to filter out
    stopwords = {
        "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
        "has", "he", "in", "is", "it", "its", "of", "on", "that", "the",
        "to", "was", "were", "will", "with", "we", "our", "you", "your",
        "they", "this", "these", "those", "can", "could", "have", "had",
        "been", "would", "should", "do", "does", "did", "please", "help"
    }
    
    return [t for t in raw_tokens if len(t) > 1 and t not in stopwords]


class KBRetriever:
    """
    BM25-based Knowledge Base Retrieval Engine.
    Loads and indexes Zycus product and troubleshooting Markdown documents.
    """
    
    def __init__(self, kb_docs: Optional[List[KnowledgeBaseDoc]] = None):
        self.docs = kb_docs if kb_docs is not None else load_knowledge_base()
        self.k1 = BM25_K1
        self.b = BM25_B
        
        # Build document corpus and inverted index
        self.corpus: List[Dict[str, Any]] = []
        self.doc_lens: List[int] = []
        self.avg_doc_len: float = 0.0
        self.doc_freqs: Dict[str, int] = {}
        self.idf: Dict[str, float] = {}
        
        self._build_index()
        
    def _build_index(self):
        """Index documents and calculate corpus statistics."""
        for doc in self.docs:
            # Combine title (with weight) and content
            weighted_text = f"{doc.title} {doc.title} {doc.title} {doc.content}"
            tokens = tokenize(weighted_text)
            
            # Count term frequencies in this document
            tf: Dict[str, int] = {}
            for t in tokens:
                tf[t] = tf.get(t, 0) + 1
                
            self.corpus.append({
                "doc_path": doc.doc_path,
                "category": doc.category,
                "title": doc.title,
                "content": doc.content,
                "sections": doc.sections,
                "tokens": tokens,
                "tf": tf,
                "len": len(tokens)
            })
            self.doc_lens.append(len(tokens))
            
            # Update document frequency for unique tokens
            for unique_term in set(tokens):
                self.doc_freqs[unique_term] = self.doc_freqs.get(unique_term, 0) + 1
                
        num_docs = len(self.corpus)
        self.avg_doc_len = sum(self.doc_lens) / max(num_docs, 1)
        
        # Calculate BM25 IDF: ln( (N - n + 0.5) / (n + 0.5) + 1 )
        for term, df in self.doc_freqs.items():
            self.idf[term] = math.log(1 + (num_docs - df + 0.5) / (df + 0.5))
            
    def _find_best_snippet(self, doc_item: Dict[str, Any], query_tokens: List[str], max_chars: int = 350) -> str:
        """Find the most relevant section/paragraph snippet in the document for the query."""
        sections = doc_item.get("sections", [])
        if not sections:
            return doc_item["content"][:max_chars] + "..." if len(doc_item["content"]) > max_chars else doc_item["content"]
            
        best_section = sections[0]
        best_score = -1
        
        for sec in sections:
            sec_text = f"{sec.get('header', '')} {sec.get('text', '')}"
            sec_tokens = set(tokenize(sec_text))
            overlap = sum(1 for qt in query_tokens if qt in sec_tokens)
            if overlap > best_score:
                best_score = overlap
                best_section = sec
                
        snippet_header = best_section.get("header", "")
        snippet_body = best_section.get("text", "")
        
        full_snippet = f"[{snippet_header}]\n{snippet_body}"
        if len(full_snippet) > max_chars:
            return full_snippet[:max_chars].rstrip() + "..."
        return full_snippet

    def search(self, query: str, top_k: int = TOP_K_KB_DOCS) -> List[Dict[str, Any]]:
        """
        Query the knowledge base using BM25 ranking.
        Returns top_k ranked documents with scores, snippets, and metadata.
        """
        query_tokens = tokenize(query)
        if not query_tokens:
            # Fallback: return default top documents with score 0.0
            return [
                {
                    "doc_path": d["doc_path"],
                    "title": d["title"],
                    "category": d["category"],
                    "score": 0.0,
                    "snippet": d["content"][:200] + "...",
                    "content": d["content"]
                }
                for d in self.corpus[:top_k]
            ]
            
        scores: List[Tuple[float, int]] = []
        
        for idx, doc_item in enumerate(self.corpus):
            doc_tf = doc_item["tf"]
            doc_len = doc_item["len"]
            score = 0.0
            
            for q_term in query_tokens:
                if q_term in doc_tf:
                    freq = doc_tf[q_term]
                    idf_val = self.idf.get(q_term, 0.1)
                    # BM25 TF formula
                    numerator = freq * (self.k1 + 1)
                    denominator = freq + self.k1 * (1 - self.b + self.b * (doc_len / self.avg_doc_len))
                    score += idf_val * (numerator / denominator)
                    
            scores.append((score, idx))
            
        # Sort descending by score, then by doc_path for determinism
        scores.sort(key=lambda item: (item[0], -len(self.corpus[item[1]]["doc_path"])), reverse=True)
        
        results = []
        for score, idx in scores[:top_k]:
            doc = self.corpus[idx]
            snippet = self._find_best_snippet(doc, query_tokens)
            results.append({
                "doc_path": doc["doc_path"],
                "title": doc["title"],
                "category": doc["category"],
                "score": round(score, 4),
                "snippet": snippet,
                "content": doc["content"]
            })
            
        return results


# Global singleton instance for easy retrieval
_global_retriever: Optional[KBRetriever] = None


def get_retriever() -> KBRetriever:
    """Get or instantiate the global KBRetriever singleton."""
    global _global_retriever
    if _global_retriever is None:
        _global_retriever = KBRetriever()
    return _global_retriever


def retrieve_kb_context(query: str, top_k: int = TOP_K_KB_DOCS) -> List[Dict[str, Any]]:
    """Convenience functional interface for KB retrieval."""
    retriever = get_retriever()
    return retriever.search(query, top_k=top_k)
