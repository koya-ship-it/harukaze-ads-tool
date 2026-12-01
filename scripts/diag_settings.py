"""調査用：キャンペーンと広告セットの「配信の設定」をそのまま出す（目的・最適化の目標・使っているイベント）。何も書き換えない。"""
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
        sys.exit('Metaのエラー: ' + e.read().decode(errors='replace')[:300])


c = get(CAMP, {'fields': 'name,objective,status,effective_status,daily_budget,bid_strategy,buying_type,smart_promotion_type,created_time,updated_time'})
print('CAMPAIGN', json.dumps(c, ensure_ascii=False))
a = get(CAMP + '/adsets', {'fields': 'name,status,effective_status,optimization_goal,billing_event,promoted_object,destination_type,attribution_spec,daily_budget,created_time,updated_time', 'limit': 50})
for s in a.get('data', []):
    print('ADSET', json.dumps(s, ensure_ascii=False))
ads = get(CAMP + '/ads', {'fields': 'name,effective_status,tracking_specs,conversion_specs,created_time', 'limit': 50})
for s in ads.get('data', [])[:30]:
    t = json.dumps(s.get('tracking_specs'), ensure_ascii=False)[:260] if s.get('tracking_specs') else '-'
    print('AD', s.get('name', '')[:40], '|', s.get('effective_status'), '| conversion_specs', json.dumps(s.get('conversion_specs'), ensure_ascii=False)[:200], '| tracking', t)
