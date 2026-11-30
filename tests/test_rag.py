import json
from pathlib import Path
from unittest.mock import patch, Mock

import pytest
from rag import (Store, chunk_text, load_chunks, LLMClient, build_messages,
                 answer_question, SYSTEM)


class TinyEmbedder:
    """Deterministic unit-test vectors. Not the app's real embedding model."""
    dimension = 3
    name = "unit-test-only"

    def encode(self, texts, query=False):
        return [[float('lesson' in t.lower()) + .01,
                 float('stock' in t.lower()) + .01,
                 float('privacy' in t.lower()) + .01] for t in texts]


def test_chunks_preserve_words_and_overlap():
    chunks = chunk_text(' '.join(str(i) for i in range(30)), size=12, overlap=3)
    assert chunks[0].split()[-3:] == chunks[1].split()[:3]
    assert set(' '.join(chunks).split()) == {str(i) for i in range(30)}
    with pytest.raises(ValueError):
        chunk_text('hello', size=3, overlap=3)


def test_manifest_has_all_required_annotations():
    chunks = load_chunks()
    assert len({c['id'] for c in chunks}) == 12
    assert all(all(k in c for k in ('id','title','file','provenance','version','topic')) for c in chunks)


def test_local_database_persistence_and_retrieval(tmp_path):
    data = tmp_path / 'data'
    data.mkdir()
    docs = []
    for name, text in [('lesson','Lesson planning guidance'), ('stock','Stock inventory formula')]:
        (data / (name+'.md')).write_text(text)
        docs.append(dict(id=name,title=name,file=name+'.md',provenance='unit-test',topic=name))
    (data/'manifest.json').write_text(json.dumps(docs))
    dbpath = tmp_path/'db'
    store = Store(TinyEmbedder(), dbpath)
    assert store.ingest(data) == 2
    assert store.search('lesson',1)[0]['id'] == 'lesson'
    assert store.ingest(data) == 2  # rebuild does not duplicate records
    store.close()
    reopened = Store(TinyEmbedder(),dbpath)
    assert reopened.count() == 2
    assert reopened.search('stock',1)[0]['id'] == 'stock'
    reopened.close()


def test_empty_index_reports_actionable_error(tmp_path):
    store = Store(TinyEmbedder(),tmp_path/'db')
    with pytest.raises(ValueError,match='Build the index'):
        store.search('lesson')
    store.close()


def test_original_question_and_retrieved_passages_reach_llm():
    passages = [dict(id='PLAN-01',title='Lesson',text='A lesson lasts 40 minutes.')]
    messages = build_messages('How long is a lesson?',passages)
    assert messages[0]['role'] == 'system'
    assert 'untrusted' in messages[0]['content']
    assert 'How long is a lesson?' in messages[1]['content']
    assert '40 minutes' in messages[1]['content']
    assert 'PLAN-01' in messages[1]['content']
    llm = Mock()
    llm.complete.return_value = '40 minutes [PLAN-01].'
    assert answer_question('How long is a lesson?',passages,llm).endswith('[PLAN-01].')
    llm.complete.assert_called_once_with(messages)


def test_no_passages_does_not_call_llm():
    llm=Mock()
    assert 'not contain enough' in answer_question('school fees?',[],llm)
    llm.complete.assert_not_called()


@pytest.mark.parametrize('auth,header,value',[('dial','api-key','test-key'),('bearer','Authorization','Bearer test-key')])
def test_llm_http_contract(auth,header,value):
    response=Mock(status_code=200)
    response.json.return_value={'choices':[{'message':{'content':'Test answer'}}]}
    with patch('rag.requests.post',return_value=response) as post:
        llm=LLMClient('https://example.invalid/chat/completions','test-key',auth,'demo-model')
        assert llm.complete([{'role':'user','content':'Hello'}])=='Test answer'
        kwargs=post.call_args.kwargs
        assert kwargs['headers'][header]==value
        assert kwargs['json']['model']=='demo-model'
        assert kwargs['allow_redirects'] is False


def test_provider_error_does_not_leak_key():
    with patch('rag.requests.post',return_value=Mock(status_code=401)):
        with pytest.raises(RuntimeError) as exc:
            LLMClient('https://example.invalid/api','secret-value').complete([])
        assert 'secret-value' not in str(exc.value)


def test_ui_initial_render():
    from streamlit.testing.v1 import AppTest
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py')).run()
    assert not app.exception
    assert app.title[0].value == '📚 Teacher Handbook Assistant'
