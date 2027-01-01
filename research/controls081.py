"""Run the remaining 142 OpenSLR 66 validation recordings in mixed mode.

A mixed draft on a Telugu-labelled recording requires investigation. This
is a script-switch stress probe, not a fluent or independent judgment.
"""
from mixed_validation07 import evaluate, validation, load, lab
import hashlib
import json

pool=list(evaluate(validation))
excluded={i*len(pool)//30 for i in range(30)}
assert len(pool)==172 and len(excluded)==30
ctc=load(lab/'indic06')

if __name__=='__main__':
    from dual_eval import te, en, sentence, errors, decode, refine_english
    from multilingual import paired_mixed, credible_switch
    from indic import bilingual
    for i,(path,ref) in enumerate(pool):
        if i in excluded:
            continue
        row=dict(index=i,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        try:
            words,meta=paired_mixed(path,te,en)
            pcm=decode(path)
            if meta['method']!='margin_consensus':
                words,_=refine_english(pcm,words,en)
            output=bilingual(ctc,pcm,words)
            if not credible_switch(output):
                raise ValueError('language_unconfirmed')
            row.update(method=meta['method'],rechecked='rechecked_opening' in meta.get('warnings',[]),
                       score=errors(ref,sentence(output)))
        except ValueError as exc:
            if str(exc)!='language_unconfirmed':
                raise
            row.update(method='abstain')
        print(json.dumps(row),flush=True)
