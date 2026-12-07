"""調査用：鍵でできること（権限の名前）と、キャンペーンの広告がどう組まれているかを出す。何も書き換えない。"""
import json, os, sys, urllib.parse, urllib.request, urllib.error

CAMP = os.environ.get('CAMPAIGN_ID', '').strip()
ver = os.environ.get('META_API_VERSION', '').strip()
base = 'https://graph.facebook.com/' + (ver + '/' if ver else '')


def get(path, params):
    url = base + path + '?' + urllib.parse.urlencode(dict(params, access_token=os.environ['META_ACCESS_TOKEN']))
    try:
        with urllib.request.urlopen(url, timeout=90) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        print('Metaのエラー', path, e.read().decode(errors='replace')[:300])
        return {}


d = get('debug_token', {'input_token': os.environ['META_ACCESS_TOKEN']}).get('data', {})
print('TOKENINFO', json.dumps({k: d.get(k) for k in ('type', 'application', 'app_id', 'expires_at', 'data_access_expires_at', 'issued_at', 'scopes')}, ensure_ascii=False))
me = get('me', {'fields': 'id'})
print('ME_HAS_ID', bool(me.get('id')))
p = get('me/permissions', {})
print('PERMISSIONS', ', '.join(f"{x.get('permission')}={x.get('status')}" for x in p.get('data', [])))
ads = get(CAMP + '/ads', {'fields': 'name,status,effective_status,adset_id,account_id,tracking_specs,creative{name,object_type,object_story_spec,asset_feed_spec,url_tags,call_to_action_type,degrees_of_freedom_spec,contextual_multi_ads,instagram_user_id,image_hash,video_id,effective_object_story_id}', 'limit': 50})
for a in ads.get('data', [])[:0]:
    print('AD', json.dumps(a, ensure_ascii=False)[:3000])

st = get(CAMP + '/ads', {'fields': 'name,status,effective_status,created_time,ad_review_feedback,issues_info,adset{name,effective_status},insights.date_preset(today){spend,impressions,inline_link_clicks}', 'limit': 100})
for a in st.get('data', []):
    ins = ((a.get('insights') or {}).get('data') or [{}])[0]
    print('ADSTATE', json.dumps({'name': a.get('name'), 'set': (a.get('adset') or {}).get('name'), 'status': a.get('status'), 'effective': a.get('effective_status'), 'created': a.get('created_time'), 'review': a.get('ad_review_feedback'), 'issues': a.get('issues_info'), 'today': ins and {k: ins.get(k) for k in ('spend', 'impressions', 'inline_link_clicks')}}, ensure_ascii=False))
