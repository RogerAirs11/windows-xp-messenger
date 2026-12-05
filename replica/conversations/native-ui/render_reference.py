from pathlib import Path as P
from lxml import etree as E
from playwright.sync_api import sync_playwright as pw,expect
import json,shutil,sys,tempfile
from PIL import Image as I
W=P(sys.argv[1])/'eleven-named/%MAINDIR%/Media/Smileys';tmp=tempfile.TemporaryDirectory();local=P(tmp.name);R=P(__file__).resolve().parents[2]/'references/conversations/native';R.mkdir(parents=True,exist_ok=True)
for f in W.iterdir():
 if f.is_file():shutil.copyfile(f,local/f.name)
# Match Windows' case-insensitive file lookup on Linux (do not edit Yahoo's HTML).
for f in local.glob('*.png'):
 if not (local/(f.stem+'.PNG')).exists():(local/(f.stem+'.PNG')).symlink_to(f)
order=[[e.get('fname')+'.png',e.findtext('shortcuts/shortcut'),e.get('fname')+'.gif',e.get('title')] for e in E.parse(str(W/'emoticons.xml')).getroot()];
# Independent PE call-site check: see page_labels.py. The caller's resource strings are not the arguments passed to the page.
labels=json.loads((R/'picker-labels.json').read_text());assert labels['actualArguments']==['','']
with pw() as a:
 b=a.chromium.launch(args=['--no-sandbox']);c=b.new_context(offline=True,viewport={'width':357,'height':172});p=c.new_page();p.goto((local/'table.html').as_uri());p.evaluate("YAHOO.Msgr.EmoticonManager.onLoad(); SetPageText('',''); YAHOO.Msgr.EmoticonManager.changeSkin('purple');");p.evaluate('(rows)=>rows.forEach(args=>AddEmoticon(...args))',order);p.mouse.move(350,1);p.evaluate('Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))');p.screenshot(path=R/'11-shipped-picker.png');box=p.locator('#Page0 .EmoticonImage').first;box.hover();p.screenshot(path=R/'11-shipped-picker-hover.png');print('Stock source',box.bounding_box(),p.locator('#TitleBar').bounding_box(),p.locator('#RightButton').bounding_box(),p.locator('#Page0 .PreviewWindow').first.bounding_box());p.locator('#RightButton').click();p.wait_for_timeout(240);p.mouse.move(350,1);p.screenshot(path=R/'11-shipped-picker-p2.png');b.close()
