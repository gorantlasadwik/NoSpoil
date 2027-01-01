"""L02 controls exercise matching logic only. Deterministic constructed word times."""
import json,sys,subprocess,tempfile
from pathlib import Path
from draft import PACKS
from correct import digest
from multilingual import span_review
caller='Aa anonymous caller evaro telusaa? Mana principal.'
# source, phrase, written cue, written phrase, earlier text, expected result
cases=[
(caller,'Mana principal',caller,'Mana principal','Nobody recognised the voice.','listen_and_compare'),
(caller,'Mana principal',caller,'Mana principal','Mana principal called.','prior_disclosure'),
(caller,'principal',caller,'principal','','incomplete_phrase'),
(caller,'Mana principal',caller,'principal','','incomplete_translation'),
('అక్కడ శ్రీ రావు గారు.','శ్రీ రావు గారు','అక్కడ శ్రీ రావు గారు.','శ్రీ రావు గారు','','listen_and_compare'),
('అక్కడ శ్రీ రావు గారు.','రావు','అక్కడ శ్రీ రావు గారు.','రావు','','incomplete_phrase'),
('అక్కడ Dr. Rao గారు.','Dr. Rao గారు','అక్కడ Dr. Rao గారు.','Dr. Rao గారు','','listen_and_compare'),
('అక్కడ Dr. Rao గారు.','Dr. Ray గారు','అక్కడ Dr. Ray గారు.','Dr. Ray గారు','','missing_or_repeated_phrase'),
('అక్కడ రాముని పిలిచారు.','రాముని','అక్కడ రాముని పిలిచారు.','రాముని','','listen_and_compare'),
('అక్కడ రాముని పిలిచారు.','రాము','అక్కడ రాముని పిలిచారు.','రాము','','missing_or_repeated_phrase'),
('ఇది నా ఫోన్!','ఫోన్','ఇది నా ఫోన్?','ఫోన్','','listen_and_compare'),
('ఇది నా ఫోన్!','phone','ఇది నా phone?','phone','','missing_or_repeated_phrase'),
('ఆ సాక్షి నా అక్క.','నా అక్క','My sister was the witness.','My sister','','answer_first'),
('ఆ సాక్షి నా అక్క.','నా అక్క','The witness was my sister.','my sister','','unverified_mapping'),
('ఆ సాక్షి నా అక్క.','నా అక్క','The witness was my sister.','my sister','','listen_and_compare'),
('ఇది Ravi, Ravi.','Ravi','ఇది Ravi.','Ravi','','missing_or_repeated_phrase')]
def exercise():
    rows=[]
    for i,(source,s,caption,t,prior,want) in enumerate(cases):
        words=[dict(token=k,start=j*250000,end=(j+1)*250000) for j,k in enumerate(source.split())]
        meta=dict(version=1,draft=True,words=words,language='mixed' if source.isascii() or any(c.isascii() and c.isalpha() for c in source) else 'te',
                  pack=PACKS['te'][1],corrections=[])
        plan=dict(version=1,spoken_phrase=s,caption=caption,written_phrase=t,prior=prior,bilingual_mapping_reviewed=i==14)
        r=span_review(meta,plan)
        assert r.get('reason',r['decision'])==want and not r['automatic'] and r['review_required'],(i,r)
        if i==0:assert r['spoken']==[5,7] and r['written']==[5,7] and r['runs'][0]['language']=='und'
        if i==6:assert [z['script'] for z in r['runs']]==['te','latin','te']
        rows.append(dict(case=i,audio='constructed',mode=meta['language'],result=r))
    return rows
if __name__=='__main__':
    rows=exercise()
    Path('evidence/phrase-tests.json').write_text(json.dumps(rows,indent=2))
    print('PASS',len(rows),'phrase tests, no automatic timing')
