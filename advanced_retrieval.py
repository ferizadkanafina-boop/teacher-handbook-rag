"""Cross-encoder source selection for single-topic handbook questions.

The unmodified Store.search is the original top-four baseline.
No reference labels or evaluation questions are consulted by this module.
"""
from rag import Store, ROOT, COLLECTION
from qdrant_client import models

RERANK_MODEL = "Xenova/ms-marco-MiniLM-L-6-v2"


class AdvancedStore(Store):
    def __init__(self, embedder, path=None, reranker=None):
        super().__init__(embedder, path)
        self.reranker = reranker

    def _reranker(self):
        if self.reranker is None:
            from fastembed.rerank.cross_encoder import TextCrossEncoder
            self.reranker = TextCrossEncoder(model_name=RERANK_MODEL, threads=2,
                                 cache_dir=str(ROOT / '.runtime' / 'reranker'))
        return self.reranker

    def select_source(self, question, candidates):
        if not candidates:
            return None
        scores = list(self._reranker().rerank(question,
                      [p['text'] for p in candidates], batch_size=12))
        return candidates[max(range(len(scores)), key=lambda i: scores[i])]['id']

    def search(self, question, top_k=4, mode='improved'):
        if mode == 'baseline':
            return super().search(question, top_k)
        if mode != 'improved':
            raise ValueError('Mode must be baseline or improved')
        candidates = super().search(question, top_k=12)
        chosen = self.select_source(question, candidates)
        if chosen is None:
            return []
        # Include all chunks of the chosen source so selecting less context does
        # not silently remove the end of the correct policy document.
        records, _ = self.db.scroll(COLLECTION, scroll_filter=models.Filter(must=[
            models.FieldCondition(key='id', match=models.MatchValue(value=chosen))]),
            limit=100, with_payload=True)
        similarity = max(p['score'] for p in candidates if p['id'] == chosen)
        return [{**r.payload, 'score': similarity,
                 'selection': 'cross-encoder source selection'}
                for r in sorted(records,key=lambda r:r.payload['chunk'])]
