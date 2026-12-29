"""Generate a scoped post-build overlay, preserving untouched APP_DATA records.
Content-only releases require explicit allow_recipe_ready and null playback dates.
"""
from pathlib import Path
import json, sys
from merge_overlay import merge,parse
from validate_verified_overlay import validate
ROOT=Path(__file__).resolve().parents[2]
def generate(payload, records, output):
    new=merge(payload, records, lambda x:validate(x,allow_recipe_ready=True))
    ids=set(records)
    old_by={r['id']:r for r in payload['recipes']}
    patches={}
    for r in new['recipes']:
        if r['id'] in ids:
            prev=old_by[r['id']]; fields={k:v for k,v in r.items() if prev.get(k)!=v}
            patches[r['id']]={'base':r['baseServings'],'recipe':fields,'combo':new['comboCards']['cards'][r['id']],'chef':new['chefCards']['cards'][r['id']]}
    assert set(patches)==ids
    code='/* 삼둥3합 TOP3 원본·조리 검수 오버레이. tools/top3/generate_overlay.py 자동 생성. 실제 재생은 별도. */\n(function(){\n"use strict";\nconst p='+json.dumps(patches,ensure_ascii=False,separators=(',',':'))+';\nconst d=window.APP_DATA;if(!d||!Array.isArray(d.recipes)||!d.comboCards||!d.chefCards)return;\nfor(const r of d.recipes){const v=Object.prototype.hasOwnProperty.call(p,r.id)?p[r.id]:null;if(!v||r.baseServings!==v.base)continue;Object.assign(r,v.recipe);d.comboCards.cards[r.id]=v.combo;d.chefCards.cards[r.id]=v.chef;}\n})();\n'
    output.write_text(code,encoding='utf-8')
    print('TOP3 content overlay:',', '.join(sorted(ids)))
    return new
if __name__=='__main__':
    _,payload,_=parse(ROOT/'assets/js/data.js')
    records=json.loads((ROOT/'data/verified_top3_recipes.json').read_text())
    generate(payload,records,ROOT/'assets/js/top3-data.js')
