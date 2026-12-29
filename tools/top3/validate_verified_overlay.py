"""Strict preflight for the future verified recipe data, never modifies app files.
Usage: python validate_verified_overlay.py /path/to/verified_top3_recipes.json [--complete]
The validator checks structure and integrity, not factual accuracy; a human/source
review and playback verification must occur separately before a record is verified.
"""
import argparse, json, re, datetime, math, pathlib, urllib.parse

ROOT=pathlib.Path(__file__).resolve().parent
MANIFEST={r['id']:r for r in json.loads((ROOT/'manifest.json').read_text())['recipes']}
VIDEO_ID=re.compile(r'^[A-Za-z0-9_-]{11}$')

def iso(s):
    try:
        return isinstance(s,str) and bool(datetime.datetime.fromisoformat(s.replace('Z','+00:00')))
    except ValueError:
        return False

def url(s):
    if not isinstance(s,str): return False
    p=urllib.parse.urlparse(s)
    return p.scheme=='https' and bool(p.hostname)

def nonempty(s): return isinstance(s,str) and bool(s.strip())
def amount(v): return type(v) in (float,int) and math.isfinite(v) and v>=0

def validate(data, complete=False, allow_recipe_ready=False):
    errors=[]
    def check(ok, msg):
        if not ok: errors.append(msg)
    if not isinstance(data,dict): return ['overlay must be a mapping keyed by recipe ID']
    check(set(data)<=set(MANIFEST), 'overlay includes out-of-scope IDs')
    if complete:
        check(set(data)==set(MANIFEST), f'missing {len(set(MANIFEST)-set(data))} curated IDs')
    for k,record in data.items():
        if k not in MANIFEST: continue
        if not isinstance(record,dict):
            errors.append(f'{k}: not object'); continue
        def err(ok,msg): check(ok,f'{k}: {msg}')
        content_only = allow_recipe_ready and record.get('status') == 'recipe_ready'
        err(content_only or record.get('status')=='verified','not verified')
        if content_only: err(record.get('releaseBasis')=='content-first-user-approved-2026-12-29','missing explicit content-release basis')
        err(iso(record.get('reviewedAt')),'missing actual review date')
        err(nonempty(record.get('style')) and nonempty(record.get('rankingMethod')),'missing style or ranking scope')
        sources=record.get('sources')
        if not isinstance(sources,list) or len(sources)!=3 or not all(isinstance(s,dict) for s in sources):
            errors.append(f'{k}: exactly three sources required'); continue
        err([s.get('rank') for s in sources]==[1,2,3],'invalid ranked source sequence')
        ids=[s.get('videoId','') for s in sources]
        err(all(isinstance(v,str) and VIDEO_ID.fullmatch(v) for v in ids) and len(set(map(str,ids)))==3,'invalid or duplicated video IDs')
        identities=[s.get('creatorId','') for s in sources]
        err(all(nonempty(i) for i in identities) and len(set(map(str,identities)))==3,'duplicate/missing creator identity')
        counts=[s.get('views') for s in sources]
        err(all(type(n)==int and n>=0 for n in counts) and counts==sorted(counts,reverse=True),'view counts must be nonnegative integers and sorted')
        for s in sources:
            err(all(nonempty(s.get(f)) for f in ('title','author','creatorId')),'source missing title/author/creator ID')
            err(iso(s.get('checkedAt')) and url(s.get('sourceUrl')),'source missing view evidence date/URL')
            err(url(s.get('recipeEvidenceUrl')),'missing actual recipe evidence URL')
            if content_only:
                err(s.get('playbackCheckedAt') is None or iso(s.get('playbackCheckedAt')),'invalid playback date')
                err(nonempty(s.get('primaryRecipeEvidence')),'missing content evidence note')
            else:
                err(iso(s.get('playbackCheckedAt')),'no actual original playback review recorded')
            if s.get('sec') is not None: err(type(s.get('sec'))==int and s['sec']>=0,'invalid video offset')
        recipe=record.get('recipe')
        if not isinstance(recipe,dict): errors.append(f'{k}: no recipe');continue
        err(recipe.get('baseServings')==MANIFEST[k]['baseServings'],'base servings changed from app')
        err(nonempty(recipe.get('time')) and nonempty(recipe.get('difficulty')),'missing time/difficulty')
        if 'tagline' in recipe: err(nonempty(recipe.get('tagline')), 'invalid recipe tagline')
        ingredients=recipe.get('ingredients')
        if not isinstance(ingredients,dict): errors.append(f'{k}: missing ingredients');continue
        ing=[]
        for group in ('main','sauce'):
            rows=ingredients.get(group)
            if not isinstance(rows,list) or not all(isinstance(i,dict) for i in rows):
                errors.append(f'{k}: invalid ingredient group {group}');continue
            ing+=rows
        err(bool(ing),'empty ingredients')
        ingids=[i.get('id','') for i in ing]
        err(all(nonempty(i) for i in ingids) and len(set(map(str,ingids)))==len(ingids),'duplicate/missing ingredient IDs')
        def attribution(item):
            rank=item.get('sourceRank')
            if rank is not None:
                err(rank in (1,2,3) and nonempty(item.get('evidenceNote')),'attribution without supporting factual note')
        for i in ing:
            err(nonempty(i.get('name')),'missing ingredient name')
            err((amount(i.get('quantity')) and nonempty(i.get('unit'))) or (i.get('quantity') is None and nonempty(i.get('amountText'))),'missing ingredient amount/unit or descriptive measure')
            attribution(i)
        steps=recipe.get('steps')
        err(isinstance(steps,list) and bool(steps) and all(isinstance(s,dict) and nonempty(s.get('text')) for s in steps),'missing cooking steps')
        if isinstance(steps,list):
            for s in steps:
                if isinstance(s,dict): attribution(s)
        tips=recipe.get('tipPoints')
        err(isinstance(tips,list) and all(isinstance(t,dict) and nonempty(t.get('text')) for t in tips),'missing/invalid tip points')
        if isinstance(tips,list):
            for t in tips:
                if isinstance(t,dict): attribution(t)
    return errors

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('overlay',type=pathlib.Path)
    parser.add_argument('--complete',action='store_true')
    args=parser.parse_args()
    result=validate(json.loads(args.overlay.read_text()),args.complete)
    if result: raise SystemExit('\n'.join(result))
    print('Schema/scope checks PASS; this is NOT a factual verification or deployment authorization.')
