"""Fixed-benchmark retrieval experiment. No LLM credentials needed."""
import hashlib, json, random, statistics, time
from datetime import datetime, timezone
from rag import ROOT, EmbeddingClient, corpus_hash
from advanced_retrieval import AdvancedStore, RERANK_MODEL


def metrics(hits, relevant):
    n=sum(h['id'] in relevant for h in hits)
    return dict(precision=n/len(hits) if hits else 0, coverage=int(n>0), chunks=len(hits), words=sum(len(h['text'].split()) for h in hits))


def summarize(rows):
    return {k:statistics.mean(r[k] for r in rows) for k in ('precision','coverage','chunks','words','latency_ms')}


def bootstrap(pairs, grouped=False):
    rng=random.Random(42); groups={}
    for p in pairs: groups.setdefault(p['source'] if grouped else p['id'],[]).append(p)
    values=[]; keys=list(groups)
    for _ in range(3000):
        sample=[p for key in rng.choices(keys,k=len(keys)) for p in groups[key]]
        b=statistics.mean(p['baseline'] for p in sample)
        if b: values.append((statistics.mean(p['improved'] for p in sample)/b-1)*100)
    values.sort()
    return [values[int(.025*len(values))],values[int(.975*len(values))]]


def main():
    cf=ROOT/'advanced_cases.json'; cases=json.loads(cf.read_text(encoding="utf-8")); rows=[]
    store=AdvancedStore(EmbeddingClient(),path=ROOT/'.runtime'/'evaluation_qdrant')
    try:
        print('Building independent evaluation index...',flush=True); count=store.ingest()
        for mode in ('baseline','improved'):
            print('Warmup '+mode,flush=True); store.search(cases[0]['question'],mode=mode)
        for repeat in range(3):
            for i,c in enumerate(cases):
                for mode in (('baseline','improved') if (i+repeat)%2==0 else ('improved','baseline')):
                    start=time.perf_counter(); hits=store.search(c['question'],mode=mode)
                    rows.append({**c,'mode':mode,'repeat':repeat+1,**metrics(hits,c['relevant_sources']),'latency_ms':(time.perf_counter()-start)*1000,'returned_sources':[h['id'] for h in hits]})
                print(f'Repeat {repeat+1}: {i+1}/{len(cases)}',flush=True)
    finally: store.close()
    summary={s:{m:summarize([r for r in rows if r['split']==s and r['mode']==m]) for m in ('baseline','improved')} for s in ('development','evaluation')}
    pairs=[{'id':c['id'],'source':c['relevant_sources'][0],**{m:statistics.mean(r['precision'] for r in rows if r['id']==c['id'] and r['mode']==m) for m in ('baseline','improved')}} for c in cases if c['split']=='evaluation']
    b,a=(summary['evaluation'][m] for m in ('baseline','improved')); uplift=(a['precision']/b['precision']-1)*100
    result=dict(created_utc=datetime.now(timezone.utc).isoformat(),baseline_commit=(ROOT/'baseline_commit.txt').read_text(encoding="utf-8").strip(),corpus_hash=corpus_hash(),cases_sha256=hashlib.sha256(cf.read_bytes()).hexdigest(),index_chunks=count,reranker=RERANK_MODEL,repeats=3,summary=summary,relative_precision_improvement_percent=uplift,query_bootstrap_95_percent=bootstrap(pairs),source_grouped_bootstrap_95_percent=bootstrap(pairs,True),rows=rows)
    result['repeat_summary']={str(rep):{m:summarize([r for r in rows if r['split']=='evaluation' and r['mode']==m and r['repeat']==rep]) for m in ('baseline','improved')} for rep in (1,2,3)}
    result['conditions']={c:{m:summarize([r for r in rows if r['condition']==c and r['mode']==m]) for m in ('baseline','improved')} for c in sorted({r['condition'] for r in rows})}
    (ROOT/'evidence'/'advanced_results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    lines=['# Measured retrieval comparison','',f"Run UTC: {result['created_utc']}",'','24 evaluation questions (two per source); 12 development questions; three repeats after warm-up. Labels fixed before measurement.','','| Evaluation metric | Original top four | Rerank + source selection |','|---|---:|---:|']
    for k in b: lines.append(f'| {k} | {b[k]:.4f} | {a[k]:.4f} |')
    lines+=['',f'**Relative context precision improvement: {uplift:.2f}%.**',f"Paired question bootstrap 95% interval: {result['query_bootstrap_95_percent']}%.",f"Bootstrap grouped by source (12 groups): {result['source_grouped_bootstrap_95_percent']}%.",f"Coverage change: {(a['coverage']-b['coverage'])*100:.2f} percentage points.",'','Precision = relevant-source chunks / returned chunks (zero for no results). Relative improvement = (improved / baseline − 1) × 100.','','## Conditions','','| Condition | Baseline precision | Improved precision | Baseline coverage | Improved coverage |','|---|---:|---:|---:|---:|']
    for c,s in result['conditions'].items():
        x,y=s['baseline'],s['improved'];lines.append(f"| {c} | {x['precision']:.3f} | {y['precision']:.3f} | {x['coverage']:.3f} | {y['coverage']:.3f} |")
    lines += ['', '## Repeat stability', '', 'Precision per mode and repeat: ' + json.dumps({rep:{m:v['precision'] for m,v in ms.items()} for rep,ms in result['repeat_summary'].items()}), '', 'Identical repeats indicate deterministic retrieval; they do not establish generalization.']
    lines+=['','## Interpretation and limits','','The original Store.search remains unchanged. The combined enhancement retrieves 12 vector candidates, reranks query–passage pairs using a cross-encoder, chooses one source, and returns all its chunks.','The smaller context budget contributes directly to precision. This experiment does not isolate reranking from source selection.','Source-level relevance is a proxy: not every sentence of the correct document necessarily answers the question. Coverage is the fraction of queries with at least one relevant-source chunk.','The benchmark is small and AI-authored. Single-topic questions only: multi-topic questions may require several sources and this strategy can discard them.','Three repeats measure run stability, not three independent samples. Bootstrap uncertainty is conditional on these questions, not a guarantee for real users. Latency excludes download and warm-up.','No LLM answer accuracy, hallucination rate or live Gemini connection was measured.','','## Reproduce','','Run `python evaluate_advanced.py`. The separate evaluation database avoids locking the app database. Raw per-query results: `evidence/advanced_results.json`.',f"Baseline commit: `{result['baseline_commit']}`",f"Corpus hash: `{result['corpus_hash']}`",f"Cases SHA256: `{result['cases_sha256']}`"]
    (ROOT/'ADVANCED_RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8');print(f'Done: {uplift:.2f}% relative precision improvement.',flush=True)

if __name__=='__main__':main()
