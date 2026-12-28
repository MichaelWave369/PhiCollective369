from pathlib import Path
import json,tempfile,os
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p, tempfile.TemporaryDirectory() as td:
    browser=p.chromium.launch(executable_path=os.environ.get('PHI_CHROMIUM') or None)
    page=browser.new_page(viewport={'width':1440,'height':1000},accept_downloads=True)
    errors=[]; remote=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.on('request',lambda r:remote.append(r.url) if r.url.startswith(('http:','https:','ws:','wss:')) else None)
    page.goto((root/'PhiHomeConstruct.html').as_uri())
    page.locator('#home-room').select_option('parallax')
    page.locator('#home-open').click()
    assert page.locator('#home-status').inner_text().startswith('Active surface: Parallax')
    page.get_by_role('button',name='Load program').click()
    page.locator('button[data-op=answer]').first.click()
    assert page.evaluate('sessions[current].events.length')==1
    page.locator('#home-desk').select_option('desk-academy')
    page.locator('#home-stage').click()
    assert '1 / 4 choices' in page.locator('#home-review-description').inner_text()
    with page.expect_download() as download:
        page.locator('#home-review-download').click()
    packet=Path(td)/'packet.json';download.value.save_as(packet)
    data=json.loads(packet.read_text())
    assert data['authority']=='NONE' and data['room_id']=='14' and data['payload']['format']=='phi.session/1'
    page.locator('#home-review-close').click()
    for surface in ['office-preview','library','arcade','workshop','forge','memory','think-tank','parallax']:
        page.locator('#home-room').select_option(surface);page.locator('#home-open').click()
        assert 'shared Construct state' in page.locator('#home-status').inner_text()
    assert page.evaluate('sessions[current].events.length')==1
    page.locator('#home-packet-file').set_input_files(packet)
    page.locator('#home-review-dialog').wait_for(state='visible')
    assert 'Imported, structurally checked' in page.locator('#home-review-warning').inner_text()
    assert page.evaluate('sessions[current].events.length')==1
    with page.expect_download() as download: page.locator('#home-payload-download').click()
    raw=Path(td)/'raw.json';download.value.save_as(raw);assert json.loads(raw.read_text())==data['payload']
    page.locator('#home-review-close').click()
    for name,change in [('authority',{'authority':'EXECUTE'}),('room',{'room_id':'37'}),('unknown',{'command':'run'}),('version',{'schema':'phi.home.construct.review/2'}),('desk',{'desk_id':'admin'}),('event',{'payload':{**data['payload'],'events':[{'id':'transfer','choice':0}]}})]:
        bad=Path(td)/(name+'.json');bad.write_text(json.dumps({**data,**change}))
        page.locator('#home-packet-file').set_input_files(bad)
        page.wait_for_function("document.getElementById('home-status').textContent.startsWith('Packet rejected:')")
        assert not page.locator('#home-review-dialog').is_visible()
        page.locator('#home-room').select_option('parallax');page.locator('#home-open').click()
    oversized=Path(td)/'oversized.json';oversized.write_bytes(b'x'*262145)
    page.locator('#home-packet-file').set_input_files(oversized)
    page.wait_for_function("document.getElementById('home-status').textContent.includes('exceeds 256 KiB')")
    page.locator('#home-room').select_option('forge');page.locator('#home-open').click()
    page.locator('#home-desk').select_option('round-table');page.locator('#home-stage').click()
    assert 'branches' in page.locator('#home-review-description').inner_text()
    assert page.locator('#home-review-context').inner_text().endswith('Round Table')
    page.locator('#home-review-close').click()
    page.locator('#home-room').select_option('think-tank');page.locator('#home-open').click()
    page.locator('#home-stage').click()
    assert 'branches' in page.locator('#home-review-description').inner_text()
    page.locator('#home-review-close').click()
    page.locator('#home-room').select_option('office-preview');page.locator('#home-open').click()
    page.screenshot(path=str(root/'receipts'/'desktop.png'))
    page.set_viewport_size({'width':390,'height':844})
    page.screenshot(path=str(root/'receipts'/'mobile.png'))
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not errors,errors
    assert not remote,remote
    browser.close()
print('PASS: real Chromium file:// launch; all eight surfaces; shared session continuity; explicit practice, workbench and lab review; export/import/extract round trip; six malformed packet rejections; oversized packet rejected; responsive width; zero observed network requests or page errors.')
