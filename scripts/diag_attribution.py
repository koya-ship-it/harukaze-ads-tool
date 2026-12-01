"""調査用：あるキャンペーンの「登録完了」「リード」を、計測の窓（広告を押した人／見ただけの人）ごとに分けて出す。
data.json は書き換えない。ログに出すだけ。"""
import json, os, sys, urllib.parse, urllib.request, urllib.error

CAMP = os.environ.get('CAMPAIGN_ID', '').strip()
SINCE, UNTIL = os.environ.get('SINCE', '').strip(), os.environ.get('UNTIL', '').strip()
ver = os.environ.get('META_API_VERSION', '').strip()
base = 'https://graph.facebook.com/' + (ver + '/' if ver else '')
WINS = ['1d_view', '1d_click', '7d_click']
KEYS = ['offsite_conversion.fb_pixel_complete_registration', 'offsite_conversion.fb_pixel_lead', 'landing_page_view', 'link_click']


def get(path, params):
    url = base + path + '?' + urllib.parse.urlencode(dict(params, access_token=os.environ['META_ACCESS_TOKEN']))
    out = []
    while url:
        try:
            with urllib.request.urlopen(url, timeout=90) as r:
                d = json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            sys.exit('Metaのエラー: ' + e.read().decode(errors='replace')[:300])
        out += d.get('data', [])
        url = d.get('paging', {}).get('next')
    return out


for label, extra in [('広告ごと・期間合計', {'level': 'ad'}), ('日ごと・キャンペーン合計', {'level': 'campaign', 'time_increment': 1})]:
    rows = get(CAMP + '/insights', dict(extra, fields='ad_name,spend,actions', limit=500,
                                         time_range=json.dumps({'since': SINCE, 'until': UNTIL}),
                                         action_attribution_windows=json.dumps(WINS)))
    print('=== ' + label + ' ===')
    for r in sorted(rows, key=lambda r: (r.get('date_start', ''), -float(r.get('spend', 0)))):
        acts = {a['action_type']: a for a in r.get('actions') or []}
        parts = []
        for k in KEYS:
            a = acts.get(k)
            if a:
                parts.append(k.split('.')[-1].replace('fb_pixel_', '') + ' 既定=' + str(a.get('value')) + ' ' + ' '.join(f'{w}={a.get(w, 0)}' for w in WINS))
        name = r.get('ad_name') or (r.get('date_start') + '〜' + r.get('date_stop'))
        print(f"{name[:44]} | 広告費 {r.get('spend')} | " + ' || '.join(parts))
