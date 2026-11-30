"""Real model integration evaluation. Stop the Streamlit app before running."""
import json
from rag import Store, EmbeddingClient, ROOT, MODEL, corpus_hash

def main():
    store=Store(EmbeddingClient())
    try:
        count=store.ingest()
        cases=json.loads((ROOT/'evaluation_cases.json').read_text())
        results=[]
        for case in cases:
            matches=store.search(case['question'])
            ids=[p['id'] for p in matches]
            results.append({**case,'retrieved_sources':ids,
                            'hit_at_1':ids[0]==case['expected_source'],
                            'hit_at_4':case['expected_source'] in ids})
        report={'embedding_model':MODEL,'dimension':384,'database':'Qdrant local',
                'dataset_sha256':corpus_hash(),'indexed_chunks':count,
                'hit_at_1':sum(r['hit_at_1'] for r in results)/len(results),
                'hit_at_4':sum(r['hit_at_4'] for r in results)/len(results),
                'cases':results,
                'limitation':'Retrieval evaluation only; no live LLM calls in this report.'}
        (ROOT/'evidence').mkdir(exist_ok=True)
        (ROOT/'evidence'/'retrieval_results.json').write_text(json.dumps(report,indent=2))
        print(json.dumps(report,indent=2))
    finally:
        store.close()

if __name__=='__main__':
    main()
