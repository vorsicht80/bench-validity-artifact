import json,sys,numpy as np,collections
H='/path/to/bv0/'
print('per-comparison relative mean difference (B-A)/A, A/A, INT1r vs INT1r_1proc (L8, L9, L15 unpinned/pinned) ; share of comparisons whose 10 pair differences all have one sign; sd across rounds')
for dr,conds in (('b1i_shared',[None]),('b1i_excl',[None]),('b1n_excl',['unpinned','samenode','onecore','crossnode'])):
    rows=[json.loads(l) for l in open(H+dr+'/raw.jsonl')]; rows=[r for r in rows if r['ok'] and abs(r['effect']-1)<1e-9]
    for c in conds:
        for k in ('K2_sort','K4_string','K5_memcpy'):
            out=[]
            for d in ('INT1r','INT1r_1proc'):
                rr=[r for r in rows if r['design']==d and r['kernel']==k and (c is None or r.get('cond')==c)]
                A=np.array([r['A'] for r in rr]); B=np.array([r['B'] for r in rr]); rel=B.mean(1)/A.mean(1)-1; dd=B-A
                same=np.mean((dd>0).all(1)|(dd<0).all(1)); out.append(f'{d}: sd {rel.std()*100:.2f}% median|rel| {np.median(abs(rel))*100:.2f}% one-sign {same*100:.0f}%')
            print(f'  {dr:11s} {str(c):9s} {k:10s} '+' | '.join(out))
