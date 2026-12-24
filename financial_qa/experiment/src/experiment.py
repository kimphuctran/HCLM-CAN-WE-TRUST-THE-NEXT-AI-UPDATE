"""Reproducible correction-memory evaluation on financial report QA.

Only content-only records enter prompts. Training labels construct memories;
calibration labels select frozen policies; held-out labels are for evaluation.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import math
from pathlib import Path
import re
import sys
import time

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runtime/python'))
from evaluation import score_prediction
from unit_normalization import canonical_finqa_target

SEED = 20261209
N_TRAIN, N_CAL, N_TEST = 64, 64, 128
MODEL_FILES = {
    'qwen05':'qwen2.5-0.5b-instruct-q4_k_m.gguf',
    'qwen15':'qwen2.5-1.5b-instruct-q4_k_m.gguf',
}
THRESHOLDS = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.65, 1.01]
TRAIN_ONLY_COMPANIES = {'ADI','ABMD','AAL','INTC','ETR','C'}

def now(): return datetime.now(timezone.utc).isoformat()
def digest(s): return hashlib.sha256(s.encode()).hexdigest()
def read_jsonl(path):
    with Path(path).open() as f: return [json.loads(x) for x in f if x.strip()]
def write_jsonl(path, rows):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    with Path(path).open('w') as f:
        for r in rows: f.write(json.dumps(r,ensure_ascii=False,allow_nan=False)+'\n')

def family(question):
    q=question.lower()
    percentage=bool(re.search(r'percent|percentage|proportion|portion|share of|growth rate|rate of (?:increase|decrease|change)',q))
    change=bool(re.search(r'change|increase|decrease|growth|decline|reduce|reduction',q))
    if percentage and change: return 'growth'
    if re.search(r'average|mean\b',q): return 'average_percent' if percentage else 'average'
    if percentage or re.search(r'ratio|per transaction|per share|per employee',q): return 'ratio'
    if change or 'difference' in q or 'more than' in q or 'less than' in q: return 'difference'
    if re.search(r'total|sum|combined|aggregate',q): return 'sum'
    return 'other'

def protected(row): return family(row['question']) in {'growth','ratio','average_percent'}

def normal_table(row):
    s=json.dumps(row['context']['table'],ensure_ascii=False,separators=(',',':'))
    return digest(re.sub(r'\s+',' ',s).strip().lower())

def finqa_target(g):
    target=g.get('execution_answer')
    if not isinstance(target,(int,float)) or isinstance(target,bool) or not math.isfinite(target):
        return None,'non_numeric_execution_target'
    a=str(g.get('answer','')).strip().replace(',','').replace('$','').replace('−','-')
    m=re.fullmatch(r'\(?\s*([-+]?\d+(?:\.\d+)?)\s*(%)?\s*\)?',a)
    if not m: return None,'non_scalar_or_ambiguous_written_answer'
    written=float(m.group(1))/(100 if m.group(2) else 1)
    if a.startswith('('): written=-abs(written)
    if abs(written-target)>max(1e-4,.02*abs(target)):
        return None,'written_and_execution_targets_do_not_agree_within_2_percent'
    return float(target),'eligible'

def tatqa_target(g):
    if g.get('answer_type')!='arithmetic': return None,'not_arithmetic'
    answer=g.get('answer')
    try: answer=float(str(answer).replace(',',''))
    except (ValueError,TypeError):return None,'non_scalar_target'
    if not math.isfinite(answer):return None,'nonfinite_target'
    if g.get('scale')=='percent':answer/=100
    return answer,'eligible'

def pick(rows,n,salt,one_per_context=True):
    ranked=sorted(rows,key=lambda x:digest(f'{SEED}:{salt}:{x["id"]}'))
    out=[]; seen=set()
    for r in ranked:
        key=r['context_id']
        if one_per_context and key in seen:continue
        out.append(r); seen.add(key)
        if len(out)==n:break
    if len(out)<n:raise RuntimeError(f'Insufficient eligible cases for {salt}: {len(out)} < {n}')
    return out

def prepare():
    directory=ROOT/'prepared'; directory.mkdir(exist_ok=True)
    if (directory/'protocol.json').exists():
        raise RuntimeError('A protocol already exists; do not silently overwrite frozen selections.')
    labels={}; contents={}; audit={}
    for dataset in ('finqa','tatqa'):
        contents[dataset]={}; labels[dataset]={}; audit[dataset]={}
        for split in ('train','dev','test'):
            rr=read_jsonl(ROOT/f'data/content_only/{dataset}_{split}.jsonl')
            gg={r['id']:r for r in read_jsonl(ROOT/f'data/gold/{dataset}_{split}.jsonl')}
            eligible=[];counts=Counter()
            for r in rr:
                target,status=(finqa_target if dataset=='finqa' else tatqa_target)(gg[r['id']])
                counts[status]+=1
                if target is not None:
                    normalisation=canonical_finqa_target(r,gg[r['id']]) if dataset=='finqa' else None
                    labels[dataset][r['id']]={**gg[r['id']],'target':normalisation['target'] if normalisation else target}
                    if normalisation:labels[dataset][r['id']]['unit_normalization']=normalisation
                    eligible.append(r)
            contents[dataset][split]=eligible
            audit[dataset][split]={'original_questions':len(rr),'eligibility':dict(counts),'eligible':len(eligible)}

    all_finqa=sum(contents['finqa'].values(),[])
    companies=sorted({x['company'] for x in all_finqa}-TRAIN_ONLY_COMPANIES,
                     key=lambda s:digest(f'{SEED}:company:{s}'))
    n=len(companies)
    train_companies=set(companies[:int(.6*n)])|TRAIN_ONLY_COMPANIES
    cal_companies=set(companies[int(.6*n):int(.8*n)])
    test_companies=set(companies[int(.8*n):])
    assert not train_companies&cal_companies and not train_companies&test_companies and not cal_companies&test_companies
    sets={'finqa':{},'tatqa':{}}
    for split,cs,count in [('train',train_companies,N_TRAIN),('calibration',cal_companies,N_CAL),('test',test_companies,N_TEST)]:
        pool=[r for r in all_finqa if r['company'] in cs]
        sets['finqa'][split]=pick(pool,count,'finqa:'+split)

    for split,source,count in [('train','train',N_TRAIN),('calibration','dev',N_CAL),('test','test',N_TEST)]:
        pool=contents['tatqa'][source]
        if split!='train':
            prior=set(normal_table(r) for old in sets['tatqa'].values() for r in old)
            pool=[r for r in pool if normal_table(r) not in prior]
        sets['tatqa'][split]=pick(pool,count,'tatqa:'+split)
    
    manifests={}
    for dataset,parts in sets.items():
        manifests[dataset]={}
        for split,rr in parts.items():
            write_jsonl(directory/f'{dataset}_{split}_inputs.jsonl',rr)
            write_jsonl(directory/f'{dataset}_{split}_gold.jsonl',[labels[dataset][r['id']] for r in rr])
            manifests[dataset][split]={'n':len(rr),'ids':[r['id'] for r in rr],
                'companies':sorted({r['company'] for r in rr if r.get('company')}),
                'contexts':len({r['context_id'] for r in rr}),
                'question_families':dict(Counter(family(r['question']) for r in rr)),
                'input_sha256':hashlib.sha256((directory/f'{dataset}_{split}_inputs.jsonl').read_bytes()).hexdigest(),
                'gold_sha256':hashlib.sha256((directory/f'{dataset}_{split}_gold.jsonl').read_bytes()).hexdigest()}
        for a,b in [('train','calibration'),('train','test'),('calibration','test')]:
            assert not ({x['id'] for x in parts[a]}&{x['id'] for x in parts[b]})
            assert not ({x['context_id'] for x in parts[a]}&{x['context_id'] for x in parts[b]})
            assert not ({normal_table(x) for x in parts[a]}&{normal_table(x) for x in parts[b]})

    protocol={'frozen_utc':now(),'seed':SEED,'purpose':'Technical feasibility experiment; no human managerial study',
        'sample_sizes_per_dataset':{'development':N_TRAIN,'calibration':N_CAL,'held_out_test':N_TEST},
        'models':MODEL_FILES,'quantization':'Q4_K_M','temperature':0.0,'max_new_tokens':64,'context_window':4096,
        'data_design':{'finqa':'Custom company-disjoint partition across all official releases; six companies inspected during development are training-only.',
                       'tatqa':'Official source splits, one question per selected context; identical selected tables excluded across parts. Company identifiers unavailable.'},
        'target_design':{'finqa':'Numeric execution target; original written-answer and execution-target agreement within max(1e-4,2 percent relative) required before sampling. Demonstrable percentage-point outputs are then converted to fractional units using explicit percentage operands and conservative unit propagation; all selected IDs remain unchanged by the amendment.',
                         'tatqa':'Arithmetic questions only; numeric answer in report units, percent-scale answers divided by 100.'},
        'selection':'SHA256 order, outcome-independent, one question per context. This is not official leaderboard evaluation.',
        'corrections':'Constructed from development-only model mistakes and expert annotations; not observed human correction logs.',
        'primary_score':'Numeric accuracy within max(1e-4,1 percent of absolute reference).',
        'protected_errors':'Invalid answers or relative absolute error >0.5 using denominator max(abs(reference),0.01). Protected question families: growth, ratio, average_percent.',
        'policy_grid':{'similarity_thresholds':THRESHOLDS,'protected_and_other_thresholds':'Cartesian product; 64 candidate policies.',
                       'minimum_calibration_reuse':8,'risk_penalty':0.5,'review_cost_per_reused_memory':0.01,
                       'hclm_constraints':'Calibration severe-error count cannot exceed baseline overall or in the protected question family.',
                       'tie_breaking':'Higher utility, higher accuracy, fewer reuses, higher thresholds.',
                       'fallback':'Baseline answer, not abstention.'},
        'inference':'A no-memory, N naive top-1 correction, B family-scoped top-1 correction. Cached prompt-identical calls reused. G/R/C are frozen policy replays choosing A or B from input-only similarity/family.',
        'conventional_gate':'G uses the same 64-policy grid selected on calibration accuracy minus the same memory-use cost. R uses the same risk-penalised utility as C but without protected-error admission constraints. C versus R isolates the extra constraints.',
        'correction_validation':'A source calculation is shown only if its evaluated result agrees with the development reference within the primary scoring tolerance. Otherwise the verified reference and fixed applicability lesson remain; original annotations are retained in the audit record.',
        'hypothesis':'HCLM admission may improve net accuracy and protected-error trade-offs relative to scoped memory; null/adverse results retained.',
        'inference_cost':'Report actual generation time and tokens separately from policy replay. Gate features do not require target outputs.',
        'limitations':['Small open models of one family','Public benchmark pretraining contamination cannot be ruled out','No real manager interactions','No real financial outcome or strategic portfolio effect','Calibration constraints are empirical, not population safety certificates'],
        'eligibility_audit':audit,'selections':manifests}
    (directory/'protocol.json').write_text(json.dumps(protocol,indent=2,ensure_ascii=False))
    (directory/'protocol.sha256').write_text(hashlib.sha256((directory/'protocol.json').read_bytes()).hexdigest()+'\n')
    print(json.dumps({'protocol':str(directory/'protocol.json'),'samples':{d:{s:len(r) for s,r in p.items()} for d,p in sets.items()},'eligibility':audit}),flush=True)

STOPWORDS=set('the a an is was were of in to for by as and or what how much many did does from during its it on at with between this that which year years company percent percentage'.split())
def words(s):return {x for x in re.findall(r'[a-z]+|\d{4}',s.lower()) if x not in STOPWORDS and len(x)>1}

def report_context(row):
    q=words(row['question']); ctx=row['context']; tab=ctx['table']
    lines=[' | '.join(str(c) for c in r) for r in tab]
    if sum(map(len,lines))>4400 and len(lines)>16:
        indices=sorted(range(1,len(lines)),key=lambda i:(-len(q&words(lines[i])),i))[:15]
        lines=[lines[0]]+[lines[i] for i in sorted(indices)]
    table='\n'.join(lines)[:4600]
    pp=ctx.get('pre_text',[])+ctx.get('post_text',[])
    pp += [x['text'] for x in ctx.get('paragraphs',[])]
    pp=[str(x) for x in pp if len(str(x).strip())>12]
    scored=sorted(enumerate(pp),key=lambda p:(-len(q&words(p[1])),p[0]))[:3]
    paragraphs='\n'.join(x[1] for x in sorted(scored))[:1800]
    return f'Table:\n{table}\nReport text:\n{paragraphs}'

def program_expression(program):
    values=[]
    operations=re.findall(r'([a-z_]+)\(([^()]*)\)',program)
    def operand(x):
        x=x.strip()
        if x.startswith('#'):return values[int(x[1:])]
        if x.startswith('const_'):x=x[6:].replace('m1','-1')
        if x.endswith('%'):return f'({x[:-1]}/100)'
        float(x.replace(',',''))
        return x.replace(',','')
    try:
        for op,args in operations:
            a,b=[operand(x) for x in args.split(',')]
            symbol={'add':'+','subtract':'-','multiply':'*','divide':'/','exp':'**'}[op]
            values.append(f'({a}{symbol}{b})')
        return values[-1] if values else ''
    except (ValueError,KeyError,IndexError):return ''

LESSONS={
 'growth':'For relative change, subtract the base amount from the later amount and divide by the base. For a percentage-point change, subtract the percentages without dividing by the base. Express percentage answers as fractions and preserve the requested direction.',
 'ratio':'Identify the requested numerator and denominator from the current report. A percentage is represented as a decimal fraction.',
 'average':'Include exactly the requested periods/items and divide their sum by their count.',
 'average_percent':'Average the requested percentage values, then express the result as a decimal fraction.',
 'difference':'Subtract in the direction specified by the current question. Do not silently turn an absolute difference into a relative change.',
 'sum':'Add only the requested components, checking that a reported total is not added again.',
 'other':'Identify the relevant current-report quantities and units. Do not reuse the source example’s literal numerical values.'}

def correction_block(memory):
    calculation=(f'Expert correction: {memory["calculation"]}\n' if memory['calculation'] else '')
    return ('Previously corrected example (a different report; reuse the reasoning only):\n'
        f'Source: {memory["id"]}\nQuestion: {memory["question"]}\n'
        f'Prior incorrect expression: {memory["prior_raw"][:100]}\n'
        +calculation+
        f'Correct result: {memory["target"]:.10g}\n'
        f'Applicability lesson: {LESSONS[memory["family"]]}\n'
        'Use the current report’s numbers, dates and units. The example is not evidence about the current company.\n')

SYSTEM=('You answer numerical questions using financial reports. Return exactly one arithmetic expression, '
        'using only numeric constants and + - * / parentheses. '
        'Use decimal fractions for ratios and percentage answers: 12% is 0.12. '
        'For a difference between two reported percentage values, also express the answer as a decimal fraction. '
        'Other amounts stay in the report’s stated units (e.g. millions). '
        'No words, explanation, variable names or equals sign. Read the requested years and direction carefully.')

def make_prompt(row,memory=None):
    mem=correction_block(memory)+'\n' if memory else ''
    body=report_context(row)+'\n'+mem+'Current question: '+row['question']+'\nArithmetic expression:'
    return '<|im_start|>system\n'+SYSTEM+'<|im_end|>\n<|im_start|>user\n'+body+'<|im_end|>\n<|im_start|>assistant\n'

class Generator:
    def __init__(self,model,threads):
        from llama_cpp import Llama,LlamaGrammar
        self.llm=Llama(model_path=str(ROOT/'models'/MODEL_FILES[model]),n_ctx=4096,n_threads=threads,
                       n_threads_batch=threads,n_batch=512,verbose=False,seed=SEED)
        self.grammar=LlamaGrammar.from_string('''root ::= ws expr ws
expr ::= term (ws [+-] ws term)*
term ::= factor (ws [*/] ws factor)*
factor ::= "-"? (number | "(" ws expr ws ")")
number ::= [0-9]+ ("." [0-9]+)?
ws ::= [ ]*
''',verbose=False)
        self.directory=ROOT/'results'/model; self.directory.mkdir(parents=True,exist_ok=True)
        self.path=self.directory/'generations.jsonl'
        self.cache={r['prompt_hash']:r for r in read_jsonl(self.path)} if self.path.exists() else {}
        self.fp=self.path.open('a')
        self.model=model
    def generate(self,row,condition,memory=None):
        prompt=make_prompt(row,memory); key=digest(prompt)
        if key in self.cache:return self.cache[key]
        token_count=len(self.llm.tokenize(prompt.encode(),add_bos=False))
        if token_count>3950:raise ValueError(f'Prompt too long {token_count} {row["id"]}')
        start=time.perf_counter()
        res=self.llm(prompt,max_tokens=64,temperature=0,repeat_penalty=1.0,grammar=self.grammar,
                      stop=['<|im_end|>','\n'],echo=False,seed=SEED)
        record={'dataset':row['dataset'],'id':row['id'],'condition':condition,'model':self.model,
                'memory_id':memory['id'] if memory else None,'prompt_hash':key,'prompt':prompt,
                'raw':res['choices'][0]['text'],'finish_reason':res['choices'][0]['finish_reason'],
                'usage':res['usage'],'seconds':time.perf_counter()-start,'utc':now()}
        self.fp.write(json.dumps(record,ensure_ascii=False,allow_nan=False)+'\n'); self.fp.flush()
        self.cache[key]=record
        return record
    def close(self):self.fp.close()

class MemoryRetriever:
    def __init__(self,memories):
        self.memories=memories
        self.vectorizer=TfidfVectorizer(ngram_range=(1,2),stop_words='english',strip_accents='unicode',sublinear_tf=True)
        self.matrix=self.vectorizer.fit_transform([m['question'] for m in memories]) if memories else None
    def retrieve(self,row,scoped):
        if not self.memories:return None,0.0
        query=self.vectorizer.transform([row['question']])
        sims=(self.matrix@query.T).toarray().ravel()
        indices=[i for i,m in enumerate(self.memories) if not scoped or m['family']==family(row['question'])]
        if not indices:return None,0.0
        i=max(indices,key=lambda x:(float(sims[x]),self.memories[x]['id']))
        return self.memories[i],float(sims[i])

def get_parts(dataset,split):
    rows=read_jsonl(ROOT/f'prepared/{dataset}_{split}_inputs.jsonl')
    gold={r['id']:r for r in read_jsonl(ROOT/f'prepared/{dataset}_{split}_gold.jsonl')}
    return rows,gold

def build_memories(generator,dataset):
    path=generator.directory/f'{dataset}_memories.json'
    if path.exists():return json.loads(path.read_text())
    rows,gold=get_parts(dataset,'train'); memories=[]; correct=0
    for i,row in enumerate(rows):
        gen=generator.generate(row,'development')
        g=gold[row['id']]; score=score_prediction(gen['raw'],g['target'])
        if score['correct']:correct+=1
        else:
            calculation=program_expression(g.get('program','')) if dataset=='finqa' else g.get('derivation','').replace(',','')
            candidates=[calculation]
            if dataset=='finqa' and g.get('unit_normalization',{}).get('transformed'):
                candidates=[f'({calculation})/100',calculation]
            if dataset=='tatqa' and g.get('scale')=='percent':candidates=[f'({calculation})/100',calculation]
            calculation=next((x for x in candidates if x and score_prediction(x,g['target'])['correct']),'')
            memories.append({'id':row['id'],'question':row['question'],'family':family(row['question']),
                'source_company':row.get('company'),'source_report':row.get('report_id'),
                'target':g['target'],'calculation':calculation,'reference_program':g.get('program',g.get('derivation','')),
                'calculation_validated':bool(calculation),
                'prior_raw':gen['raw'],'prior_score':score,'provenance':'Constructed from a development model error and original expert annotation.'})
        if (i+1)%16==0:print(json.dumps({'stage':'development','model':generator.model,'dataset':dataset,'done':i+1,'total':len(rows),'correct':correct}),flush=True)
    path.write_text(json.dumps(memories,indent=2,ensure_ascii=False,allow_nan=False))
    return memories

def run_part(generator,dataset,split,memories):
    path=generator.directory/f'{dataset}_{split}_scored.jsonl'
    if path.exists():
        completed=read_jsonl(path)
    else:completed=[]
    done={x['id'] for x in completed}
    rows,gold=get_parts(dataset,split); retriever=MemoryRetriever(memories)
    with path.open('a') as out:
        for i,row in enumerate(rows):
            if row['id'] in done:continue
            naive,ns=retriever.retrieve(row,False); scoped,ss=retriever.retrieve(row,True)
            preds={}
            for policy,memory in [('A',None),('N',naive),('B',scoped)]:
                gen=generator.generate(row,policy,memory)
                preds[policy]={'prompt_hash':gen['prompt_hash'],'memory_id':gen['memory_id'],
                    'score':score_prediction(gen['raw'],gold[row['id']]['target']),
                    'usage':gen['usage'],'seconds':gen['seconds']}
            record={'dataset':dataset,'split':split,'id':row['id'],'company':row.get('company'),
                'context_id':row['context_id'],'cluster':row.get('company') or row['context_id'],
                'family':family(row['question']),'protected':protected(row),'target':gold[row['id']]['target'],
                'naive_similarity':ns,'scoped_similarity':ss,'has_scoped_memory':scoped is not None,'predictions':preds}
            out.write(json.dumps(record,ensure_ascii=False,allow_nan=False)+'\n');out.flush(); completed.append(record)
            if (i+1)%16==0 or i+1==len(rows):
                print(json.dumps({'stage':split,'model':generator.model,'dataset':dataset,'done':i+1,'total':len(rows),
                    'accuracy_A':sum(x['predictions']['A']['score']['correct'] for x in completed)/len(completed),
                    'accuracy_B':sum(x['predictions']['B']['score']['correct'] for x in completed)/len(completed)}),flush=True)
    return completed

def policy_summary(rows,t_other,t_protected):
    correct=severe=protected_severe=reuses=0
    for r in rows:
        use=r['has_scoped_memory'] and r['scoped_similarity']>=(t_protected if r['protected'] else t_other)
        score=r['predictions']['B' if use else 'A']['score']
        correct+=bool(score['correct']);severe+=bool(score['severe'])
        protected_severe+=bool(score['severe']) and r['protected'];reuses+=bool(use)
    return {'other_threshold':t_other,'protected_threshold':t_protected,'correct':correct,'severe':severe,
        'protected_severe':protected_severe,'reuses':reuses,'accuracy':correct/len(rows),
        'utility':(correct-.5*severe-.01*reuses)/len(rows),
        'ordinary_utility':(correct-.01*reuses)/len(rows)}

def calibrate(directory,dataset,rows):
    path=directory/f'{dataset}_frozen_gates.json'
    if path.exists():return json.loads(path.read_text())
    baseline=policy_summary(rows,1.01,1.01)
    candidates=[]
    for t0 in THRESHOLDS:
        for tp in THRESHOLDS:
            r=policy_summary(rows,t0,tp)
            r['enough_support']=r['reuses']==0 or r['reuses']>=8
            r['protected_admissible']=r['severe']<=baseline['severe'] and r['protected_severe']<=baseline['protected_severe']
            candidates.append(r)
    standard=max([r for r in candidates if r['enough_support']],
                 key=lambda r:(r['ordinary_utility'],r['correct'],-r['reuses'],r['other_threshold'],r['protected_threshold']))
    risk_standard=max([r for r in candidates if r['enough_support']],
                 key=lambda r:(r['utility'],r['correct'],-r['reuses'],r['other_threshold'],r['protected_threshold']))
    hclm=max([r for r in candidates if r['enough_support'] and r['protected_admissible']],
             key=lambda r:(r['utility'],r['correct'],-r['reuses'],r['other_threshold'],r['protected_threshold']))
    out={'frozen_utc':now(),'dataset':dataset,'baseline_calibration':baseline,'G':standard,'R':risk_standard,'C':hclm,
         'grid':candidates,'warning':'Calibration screening constraints are empirical. No population risk certificate is asserted.'}
    path.write_text(json.dumps(out,indent=2))
    print(json.dumps({'stage':'gates_frozen','dataset':dataset,'G':standard,'C':hclm}),flush=True)
    return out

def run(model,threads):
    if not (ROOT/'prepared/protocol.json').exists():raise RuntimeError('Freeze protocol first')
    g=Generator(model,threads)
    started=now()
    # All model-specific gates are frozen before this run generates any held-out test outputs.
    memories={}
    for dataset in ('finqa','tatqa'):
        memories[dataset]=build_memories(g,dataset)
        calibration=run_part(g,dataset,'calibration',memories[dataset])
        calibrate(g.directory,dataset,calibration)
    (g.directory/'calibration_complete.json').write_text(json.dumps({'utc':now(),'model':model}))
    for dataset in ('finqa','tatqa'):
        run_part(g,dataset,'test',memories[dataset])
    g.close()
    (g.directory/'run_complete.json').write_text(json.dumps({'started_utc':started,'completed_utc':now(),'model':model,
        'threads':threads,'seed':SEED,'python':sys.version,'llama_cpp':importlib.metadata.version('llama-cpp-python')},indent=2))
    print(json.dumps({'stage':'complete','model':model}),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('prepare')
    rr=sub.add_parser('run');rr.add_argument('--model',choices=list(MODEL_FILES),required=True);rr.add_argument('--threads',type=int,default=5)
    args=parser.parse_args()
    if args.command=='prepare':prepare()
    elif args.command=='run':run(args.model,args.threads)
