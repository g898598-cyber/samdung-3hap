"""Apply an independently reviewed canonical overlay to generated APP_DATA; never deploy.
Works as LAST build step after legacy auto-tagging. No claimed verification is manufactured.
"""
import argparse, copy, json, pathlib, re, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from validate_verified_overlay import validate, MANIFEST
PREFIX='window.APP_DATA = '
def parse(path):
    txt=path.read_text(); start=txt.index(PREFIX)+len(PREFIX)
    obj,n=json.JSONDecoder().raw_decode(txt[start:])
    return txt[:start],obj,txt[start+n:]
def merge(data, overlay, validator=validate):
    errors=validator(overlay)
    if errors: raise ValueError('\n'.join(errors))
    out=copy.deepcopy(data)
    recipes={r['id']:r for r in out['recipes']}
    if len(recipes)!=len(out['recipes']): raise ValueError('duplicate recipe IDs')
    if not set(overlay)<=set(recipes): raise ValueError('missing recipe IDs in APP_DATA')
    for rid, rec in overlay.items():
        r=recipes[rid]; p=rec['recipe']; src=rec['sources']
        if r['baseServings']!=p['baseServings']: raise ValueError(rid+': servings mismatch')
        # Current app time field numeric minutes; retain exact textual range in metadata.
        m=re.fullmatch(r'(\d+)(?:[~–-](\d+))?분',p['time'].strip())
        if not m: raise ValueError(rid+': time needs numeric minute or minute range')
        time=int(m.group(2) or m.group(1))
        def label(row):
            rank=row.get('sourceRank')
            return src[rank-1]['author'] if rank in (2,3) else ''
        def prose(row):
            note=label(row)
            return row['text']+(' ('+note+')' if note else '')
        groups={}; comb={}
        for group,cardgroup in [('main','ing'),('sauce','sauce')]:
            groups[group]=[]; comb[cardgroup]=[]
            for x in p['ingredients'][group]:
                unit=x['unit'] if x['quantity'] is not None else x['amountText']
                name=x['name']+(' · '+x['usage'] if x.get('usage') else '')+(' (선택)' if x.get('optional') else '')
                if any(row['n']==name for gg in groups.values() for row in gg):
                    raise ValueError(rid+': duplicate ingredient display name '+name)
                item={'id':x['id'],'n':name,'q':x['quantity'],'u':unit,'verifiedQuantity':True}
                if label(x): item['note']=label(x)
                groups[group].append(item)
                comb[cardgroup].append(dict(item,u={'큰술':'T','작은술':'t'}.get(unit,unit)))
        steps=[{'title':s.get('title') or '조리 '+str(i+1),'desc':prose(s),'timer':s.get('timer')} for i,s in enumerate(p['steps'])]
        tips=[prose(t) for t in p['tipPoints']]
        r.update(ingredients=groups,steps=steps,handling=p.get('handling',''),tipPoints=tips,
                 tips={},time=time,difficulty=p['difficulty'],verifiedTop3=copy.deepcopy(src),
                 verifiedReview={'reviewedAt':rec['reviewedAt'],'style':rec['style'],'rankingMethod':rec['rankingMethod'],'timeLabel':p['time'],'status':rec['status'],'releaseBasis':rec.get('releaseBasis'),'playbackStatus':'confirmed' if all(s.get('playbackCheckedAt') for s in src) else 'pending'})
        if p.get('tagline'): r['tagline']=p['tagline']
        # Old unverified short and videos are superseded only for this ID.
        r['short']={**src[0],'type':'yt','url':'https://www.youtube.com/watch?v='+src[0]['videoId']}
        r['videos']={}
        out['comboCards']['cards'][rid]={'title':r.get('dish') or r['name'],'time':time,'diff':r['difficulty'],'base':r['baseServings'],**comb,'steps':[{'t':s['desc']} for s in steps]}
        # Three point cards preserve ranking. No invented tips for a rank without a distinctive addition.
        cards=[]
        for rank in (1,2,3):
            t=[{'t':prose(x),'k':[]} for x in p['tipPoints'] if (x.get('sourceRank') or 1)==rank]
            if not t: t=[{'t':'별도 추가 비법 없음','k':[]}]
            cards.append({'k':'top'+str(rank),'time':p['time'],'tips':t,'steps':[]})
        out['chefCards']['cards'][rid]={'lead':'원본 영상 참고 (실제 재생 별도 확인)' if rec['status']=='recipe_ready' else '검증된 원본 영상 참고','cards':cards}
    for old,new in zip(data['recipes'],out['recipes']):
        assert old['id']==new['id']
        if old['id'] not in overlay: assert old==new
    for key in ('chefCards','comboCards'):
        assert all(out[key]['cards'][k]==v for k,v in data[key]['cards'].items() if k not in overlay)
    assert all(out[k]==v for k,v in data.items() if k not in ('recipes','chefCards','comboCards'))
    return out
def main():
    a=argparse.ArgumentParser(); a.add_argument('input',type=pathlib.Path); a.add_argument('overlay',type=pathlib.Path); a.add_argument('output',type=pathlib.Path); args=a.parse_args()
    if args.input.resolve()==args.output.resolve(): raise SystemExit('Refusing in-place writes')
    pre,data,post=parse(args.input); new=merge(data,json.loads(args.overlay.read_text()))
    args.output.write_text(pre+json.dumps(new,ensure_ascii=False,separators=(',',':'))+post)
if __name__=='__main__': main()
