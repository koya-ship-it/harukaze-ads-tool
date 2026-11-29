#!/usr/bin/env python3
"""deals.json に成約を1行足す。値は環境変数で受け取る（DEAL_TARGET / DEAL_COUNT / DEAL_AMOUNT / DEAL_DATE / DEAL_MEMO）。
広告ツールは公開ページなので、お客さんの名前や連絡先は入れない。"""
import datetime, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'deals.json')
JST = datetime.timezone(datetime.timedelta(hours=9))
now = datetime.datetime.now(JST)
env = lambda k: unicodedata.normalize('NFKC', os.environ.get(k, '')).strip()


def num(v, name):
    v = re.sub(r'[,円¥\s]', '', v)
    if not re.fullmatch(r'-?\d+', v):
        sys.exit(f'{name}は数字だけで入れてください（入っていた値：{v or "空"}）。')
    return int(v)


data = json.load(open(os.path.join(ROOT, 'data.json'), encoding='utf-8'))
target = re.sub(r'\D', '', env('DEAL_TARGET'))
ad = next((c for c in data['creatives'] if c['id'] == target), None)
camp = next((c for c in data['campaigns'] if c['id'] == (ad['campaignId'] if ad else target)), None)
if not camp:
    sys.exit(f'番号 {target or "（空）"} の広告もキャンペーンも見つかりません。広告ツールの「成約を記入する」でコピーした番号を貼ってください。')

count, amount = num(env('DEAL_COUNT'), '件数'), num(env('DEAL_AMOUNT'), '売上')
if count == 0 or abs(count) > 999:
    sys.exit('件数は 1〜999（消す時は -1〜-999）で入れてください。')
if (amount < 0) != (count < 0) and amount != 0:
    sys.exit('件数と売上の向きをそろえてください（足す時は両方プラス、消す時は両方マイナス）。')

d = env('DEAL_DATE').replace('/', '-')
if not d:
    day = now.date()
else:
    m = re.fullmatch(r'(?:(\d{4})-)?(\d{1,2})-(\d{1,2})', d)
    if not m:
        sys.exit('日付は 2026-11-30 の形で入れてください。')
    try:
        day = datetime.date(int(m.group(1) or now.year), int(m.group(2)), int(m.group(3)))
    except ValueError:
        sys.exit('その日付はありません。')
if day > now.date():
    sys.exit('日付が未来になっています。')

items = json.load(open(PATH, encoding='utf-8')) if os.path.exists(PATH) else []
items.append({
    'id': 'd' + now.strftime('%Y%m%d%H%M%S'), 'date': day.isoformat(),
    'adId': ad['id'] if ad else None, 'campaignId': camp['id'],
    'count': count, 'amount': amount, 'memo': env('DEAL_MEMO')[:200],
    'addedAt': now.replace(microsecond=0).isoformat(),
})
with open(PATH, 'w', encoding='utf-8') as f:
    json.dump(items, f, ensure_ascii=False, indent=1)
    f.write('\n')
print(f'記入しました：{camp["name"]} / {ad["name"] if ad else "導線全体"}・{day}・{count}件・{amount:,}円（合計 {len(items)}行）')
