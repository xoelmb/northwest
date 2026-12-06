"""Normalize Xunta metadata into a separate CC BY-SA candidate layer, not canonical works."""
import argparse, collections, hashlib, json, re, unicodedata
from pathlib import Path
import pandas as pd

LICENSE = 'https://creativecommons.org/licenses/by-sa/4.0/'
PROVIDERS = {
    'xunta-bic': {'catalogue':'https://abertos.xunta.gal/catalogo/administracion-publica/-/dataset/0375/bens-interese-cultural-bic', 'attribution':'Xunta de Galicia, Consellería de Cultura, Lingua e Xuventude'},
    'xunta-litoral': {'catalogue':'https://abertos.xunta.gal/catalogo/cultura-ocio-deporte/-/dataset/0696/catalogo-bienes-valor-cultural-litoral-galicia', 'attribution':'Xunta de Galicia, Consellería de Medio Ambiente e Cambio Climático'},
}

def clean(x):
    v = str(x).strip()
    return None if v in ('', '-') else v

def norm(x):
    return ' '.join(re.findall(r'\w+', ''.join(c for c in unicodedata.normalize('NFKD', (x or '').casefold()) if not unicodedata.combining(c))))

def read(path, provider):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    sheets = pd.read_excel(path, sheet_name=None, dtype=str, keep_default_na=False)
    expected = {'BIC', 'INC'} if provider == 'xunta-bic' else {'0'}
    if set(sheets) != expected: raise ValueError(f'Unexpected sheets: {list(sheets)}')
    records, rejects = [], []
    for sheet, df in sheets.items():
        bic = provider == 'xunta-bic'
        id_col = ('ID_BIC' if sheet == 'BIC' else 'COD_P') if bic else 'FICHA'
        name_col = 'NOME' if bic else 'DENOMINACIÓN'
        columns = [id_col, name_col, 'PROVINCIA', 'CONCELLO'] + (['INTERESE','NATUREZA','CONDICION','CATEGORIA','DATA','DISPOSICION'] if bic else ['TIPO','Situación'])
        if set(columns) - set(df.columns): raise ValueError(f'Missing columns: {set(columns)-set(df.columns)}')
        for i, (_, row) in enumerate(df.iterrows(), 2):
            native, name = clean(row[id_col]), clean(row[name_col])
            if not native or not name:
                rejects.append({'provider':provider,'sheet':sheet,'row':i,'reason':'missing native ID or name'})
                continue
            r = {'id':f'candidate:{provider}:{sheet}:{native}', 'native_id':native,'name':name,
                 'provider':provider,'sheet':sheet,'row':i,'source_sha256':digest,
                 'province':clean(row['PROVINCIA']), 'municipality':clean(row['CONCELLO']),
                 'source_category':clean(row['CATEGORIA' if bic else 'TIPO']),
                 'registry_status':('declared' if sheet=='BIC' else 'proceeding_open') if bic else 'coastal_inventory',
                 'creation_date':None,'image_rights':'unknown','editorial_status':'unreviewed',
                 'metadata_license':LICENSE, **PROVIDERS[provider]}
            if bic:
                r.update(interest_code=clean(row['INTERESE']),nature=clean(row['NATUREZA']),condition=clean(row['CONDICION']),legal_date_raw=clean(row['DATA']),legal_instrument=clean(row['DISPOSICION']),registry_reference=clean(row['ID_RAGE' if sheet=='BIC' else 'RAGE_P']))
            else: r['coastal_zone_status']=clean(row['Situación'])
            records.append(r)
    if len({r['id'] for r in records}) != len(records): raise ValueError('Duplicate native IDs')
    return records,rejects

def write_jsonl(path, rows):
    path.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')

def run(bic_path,litoral_path,out):
    a,ra=read(bic_path,'xunta-bic'); b,rb=read(litoral_path,'xunta-litoral'); all_rows=a+b
    def groups(rows):
        g=collections.defaultdict(list)
        for r in rows:
            if r['municipality']: g[(norm(r['name']),norm(r['municipality']))].append(r['id'])
        return g
    ga,gb=groups(a),groups(b)
    matches=[{'name_key':k[0],'municipality_key':k[1],'bic_ids':ga[k],'litoral_ids':gb[k],'status':'candidate_only'} for k in sorted(ga.keys() & gb.keys())]
    repeats=[{'provider':p,'name_key':k[0],'municipality_key':k[1],'ids':v,'status':'candidate_only'} for p,g in [('xunta-bic',ga),('xunta-litoral',gb)] for k,v in sorted(g.items()) if len(v)>1]
    summary={'records':len(all_rows),'by_registry':dict(collections.Counter(r['registry_status'] for r in all_rows)), 'coastal_categories':dict(collections.Counter(r['source_category'] for r in b)), 'coastal_provinces':dict(collections.Counter(r['province'] for r in b)), 'bic_interest_codes':dict(collections.Counter(r['interest_code'] for r in a if r['sheet']=='BIC')), 'rejects':len(ra+rb), 'cross_source_match_groups':len(matches),'bic_matched_rows':sum(len(x['bic_ids']) for x in matches),'litoral_matched_rows':sum(len(x['litoral_ids']) for x in matches),'within_source_repeat_groups':dict(collections.Counter(x['provider'] for x in repeats)), 'source_sha256':{r['provider']:r['source_sha256'] for r in all_rows},'canonical_promotions':0,'rights_cleared_images':0}
    out.mkdir(parents=True,exist_ok=True)
    for name,rows in [('candidates',all_rows),('rejects',ra+rb),('cross_source_matches',matches),('within_source_repeats',repeats)]: write_jsonl(out/(name+'.jsonl'),rows)
    (out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--bic',type=Path,required=True);p.add_argument('--litoral',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();run(a.bic,a.litoral,a.out)
