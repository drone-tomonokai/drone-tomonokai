# コラムのトップ画像（1200×675）を作るスクリプト
# 使い方：python3 _thumbs/make_column_thumbs.py            … すべて
#         python3 _thumbs/make_column_thumbs.py <slug> ...  … 指定した記事だけ
# _thumbs/<slug>.html を書き出し、Chromeで撮影して assets/img/columns/<slug>.jpg に保存します（写真入りなのでJPGで軽くする）。
# 背景写真は _thumbs/bg/<slug>.jpg（Unsplashの無料写真。出典は各記事の image_credit に記載）
import os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

# 物の写真を使う記事：主役が問いの帯と答えのカードに隠れないよう、写真の幅・左・上（px）を指定する。
# 4つめは端のぼかし方（写真が画面に足りない側を、ぼかした同じ写真になじませる）。カメラ画面の枠とRECは付けない
PHOTO = {
  'no-alcohol-flight':       (1200, 0, -410, ''),
  'visual-line-of-sight':    (1500, -120, -315, ''),
  'flight-log-basics':       (1600, -400, -370, ''),
  'registration-basics':     (960, -170, -260, 'linear-gradient(to right,#000 70%,transparent)'),
  'drone-essential-items':   (1300, -100, -90, ''),
  'used-drone-registration': (1000, -100, 180, 'linear-gradient(to bottom,transparent,#000 22%),linear-gradient(to right,#000 75%,transparent)'),
  'accident-first-steps':    (1250, -200, -505, 'linear-gradient(to right,#000 80%,transparent)'),
}

# slug: (カテゴリ, 問い, 答え, 写真の位置)
COLS = {
  'visual-line-of-sight':     ('制度・ルール', 'スマホの画面を見て<br>飛ばすのは「目視」？', '自分の目で<br>機体を見ること', '50% 50%'),
  'winter-sunset-flight':     ('制度・ルール', '12月の夕方、<br>何時まで飛ばせる？', '日の入りまで。<br>東京は16時半ごろ', '50% 50%'),
  'no-alcohol-flight':        ('制度・ルール', 'お酒を少しだけ。<br>飛ばしていい？', '量にかかわらず<br>飛ばさない', '50% 60%'),
  'used-drone-registration':  ('制度・ルール', '中古のドローン、<br>登録はそのまま？', '譲ったら<br>15日以内に手続き', '50% 50%'),
  'flight-log-basics':        ('制度・ルール', '飛行日誌は、<br>つけないとダメ？', '特定飛行なら義務。<br>罰金もある', '50% 50%'),
  'sky-info-apps':            ('空の知識', 'いま頭の上、<br>何が飛んでる？', '無料アプリ3つで<br>見える', '50% 50%'),
  'chiriin-map-airspace':     ('制度・ルール', '飛ばしていい場所、<br>どう調べる？', '地理院地図で<br>無料で確認できる', '50% 50%'),
  'drone-essential-items':    ('飛ばし方', '本体のほかに、<br>何を買えばいい？', '最初は<br>この5つでいい', '50% 50%'),
  'drone-flight-navi':        ('制度・ルール', 'ここ、<br>飛ばしていいの？', 'スマホのアプリで<br>まとめて確認', '50% 50%'),
  'kirishima-drone-gensaishi':('ニュース', '全国最年少の<br>ドローン減災士は？', '霧島市の<br>中学3年生（14歳）', '50% 50%'),
  'registration-basics':      ('制度・ルール', 'そのドローン、<br>登録が必要？', '100g以上なら<br>登録が必要', '50% 50%'),
  'accident-first-steps':     ('制度・ルール', 'ぶつけてしまったら、<br>まず何をする？', '止める・助ける・<br>知らせる', '50% 50%'),
}

LOGO = '<svg width="30" height="30" viewBox="0 0 32 32"><circle cx="9" cy="9" r="4.2" fill="none" stroke="#FF4F00" stroke-width="2.4"/><circle cx="23" cy="9" r="4.2" fill="none" stroke="#FF4F00" stroke-width="2.4"/><circle cx="9" cy="23" r="4.2" fill="none" stroke="#fff" stroke-width="2.4"/><circle cx="23" cy="23" r="4.2" fill="none" stroke="#fff" stroke-width="2.4"/><rect x="12.5" y="12.5" width="7" height="7" rx="2" fill="#fff"/></svg>'

# ドローンのカメラ画面の枠（四隅のかぎ括弧と中央の十字）
OSD = '<svg class="osd" viewBox="0 0 1200 675" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"><path d="M40 120V40h80M1160 120V40h-80M40 555v80h80M1160 555v80h-80"/><path d="M600 318v-26M600 358v26M580 338h-26M620 338h26" stroke-width="4"/></svg>'

CSS = '''html,body{margin:0}
.c{position:relative;width:1200px;height:675px;overflow:hidden;font-family:"Zen Kaku Gothic New",sans-serif}
.bg{position:absolute;inset:0;width:1200px;height:675px;object-fit:cover}
.shade{position:absolute;inset:0;background:linear-gradient(to bottom,rgba(0,0,0,.42),rgba(0,0,0,0) 24%,rgba(0,0,0,0) 72%,rgba(0,0,0,.42))}
.osd{position:absolute;inset:0;filter:drop-shadow(0 1px 2px rgba(0,0,0,.5))}
.top{position:absolute;left:64px;right:64px;top:40px;display:flex;justify-content:space-between;align-items:center}
.pill{background:#FF4F00;color:#fff;font-weight:700;font-size:24px;padding:6px 18px;border-radius:999px}
.rec{display:flex;align-items:center;gap:10px;color:#fff;font-family:"Barlow Condensed",sans-serif;font-weight:700;font-size:34px;letter-spacing:.04em;text-shadow:0 1px 4px rgba(0,0,0,.8)}
.rec i{width:18px;height:18px;border-radius:50%;background:#FF3B30;display:inline-block}
.q{position:absolute;left:64px;top:124px;font-weight:900;font-size:64px;line-height:1.3;color:#fff}
.q span{background:rgba(10,20,30,.7);padding:2px 16px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.a{position:absolute;right:64px;bottom:64px;background:#fff;border:6px solid #000;border-radius:26px;padding:26px 36px 30px;box-shadow:12px 12px 0 #FF4F00}
.am{font-family:"Barlow Condensed",sans-serif;font-weight:700;font-size:56px;line-height:1;color:#FF4F00}
.at{font-weight:900;font-size:58px;line-height:1.3;color:#000;margin-top:8px}
.brand{position:absolute;left:64px;bottom:58px;display:flex;align-items:center;gap:10px;font-weight:900;font-size:24px;color:#fff;text-shadow:0 1px 4px rgba(0,0,0,.85)}
.brand svg{filter:drop-shadow(0 1px 3px rgba(0,0,0,.7))}'''

def html(slug, cat, q, a, pos):
    q = q.replace('<br>', '</span><br><span>')
    bg = f'<img class="bg" src="bg/{slug}.jpg" style="object-position:{pos}" alt="">'
    osd, rec = OSD, '<span class="rec"><i></i>REC</span>'
    if slug in PHOTO:
        w, x, y, mask = PHOTO[slug]
        m = f';-webkit-mask-image:{mask};-webkit-mask-composite:source-in' if mask else ''
        under = f'<img class="bg" src="bg/{slug}.jpg" style="filter:blur(40px);transform:scale(1.2)" alt="">' if mask else ''
        bg = under + f'<img src="bg/{slug}.jpg" style="position:absolute;width:{w}px;left:{x}px;top:{y}px{m}" alt="">'
        osd = rec = ''
        if slug == 'drone-essential-items':  # 元の写真が暗いので明るくする
            bg = bg.replace('style="', 'style="filter:brightness(1.45);')
    return f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@700;900&family=Barlow+Condensed:wght@700&display=block">
<style>
{CSS}
</style></head><body><div class="c">
{bg}
<div class="shade"></div>{osd}
<div class="top"><span class="pill">{cat}</span>{rec}</div>
<div class="q"><span>{q}</span></div>
<div class="a"><div class="am">A.</div><div class="at">{a}</div></div>
<div class="brand">{LOGO}ドローン友の会</div>
</div></body></html>
'''

for slug in (sys.argv[1:] or COLS):
    src = os.path.join(ROOT, '_thumbs', slug + '.html')
    out = os.path.join(ROOT, 'assets/img/columns', slug + '.jpg')
    png = os.path.join(tempfile.gettempdir(), slug + '.png')
    with open(src, 'w') as f:
        f.write(html(slug, *COLS[slug]))
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--window-size=1200,675',
                    '--virtual-time-budget=8000', '--screenshot=' + png, 'file://' + src],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '85', png, '--out', out],
                   check=True, stdout=subprocess.DEVNULL)
    os.remove(png)
    print('ok', slug)
