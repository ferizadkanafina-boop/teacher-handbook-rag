import json
from unittest.mock import Mock, patch
import pytest
from advanced_retrieval import AdvancedStore
from rag import Store
from evaluate_advanced import metrics, bootstrap
from test_rag import TinyEmbedder


def test_metrics_penalize_empty_and_wrong_context():
    assert metrics([],['A'])['precision']==0
    assert metrics([{'id':'B','text':'wrong'}],['A'])['coverage']==0
    m=metrics([{'id':'A','text':'yes'},{'id':'B','text':'no'}],['A'])
    assert m['precision']==.5 and m['coverage']==1


def test_source_selection_and_full_source_context(tmp_path):
    folder=tmp_path/'data';folder.mkdir()
    (folder/'a.md').write_text('lesson '*180)
    (folder/'b.md').write_text('stock '*180)
    (folder/'manifest.json').write_text(json.dumps([dict(id=x,title=x,file=x+'.md',provenance='test',topic=x) for x in ('a','b')]))
    reranker=Mock();reranker.rerank.side_effect=lambda q,docs,**kw:[10 if 'stock' in t else 0 for t in docs]
    store=AdvancedStore(TinyEmbedder(),tmp_path/'db',reranker)
    try:
        store.ingest(folder)
        baseline=Store.search(store,'lesson',4)
        assert store.search('lesson',mode='baseline')==baseline
        hits=store.search('lesson',mode='improved')
        assert len(hits)==2 and {h['id'] for h in hits}=={'b'}
        assert [h['chunk'] for h in hits]==[0,1]
        with pytest.raises(ValueError):store.search('lesson',mode='unknown')
    finally:store.close()


def test_bootstrap_resamples_queries_not_repeat_runs():
    pairs=[dict(id=str(i),source=str(i//2),baseline=.5,improved=1) for i in range(6)]
    assert bootstrap(pairs)==[100,100]
    assert bootstrap(pairs,True)==[100,100]
