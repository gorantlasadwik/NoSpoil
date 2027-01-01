from indic_spacing import *
from indic import stable
if __name__=='__main__':
 for k in ['original','additional']:
    inp=[(ref,base,ctc) for group,ref,base,ctc in records() if group==k]
    for fn in [lambda a,b:a,lambda a,b:b,stable]:
        errs=[errors(ref,sentence(fn(a,b))) for ref,a,b in inp]
        print(k,[sum(row[v] for row in errs) for v in ['words','word_errors','chars','char_errors','exact']])
