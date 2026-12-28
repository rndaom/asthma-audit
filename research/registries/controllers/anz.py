import re, html, time, zipfile, urllib.request as req, urllib.parse as parse
from pathlib import Path
import xml.etree.ElementTree as tree
for id in ('369311','370122','care'):
  base = 'https://www.anzctr.org.au/Trial/Registration/TrialReview.aspx?' + ('ACTRN=12620001091998' if id=='care' else 'id='+id)
  path = Path('scratch',id)
  path.parent.mkdir(exist_ok=True)
  if not path.exists():
    path.write_bytes(req.urlopen(base,timeout=20).read())
  text = path.read_text()
  print(id,re.findall('TXPRIMARYOUTCOME_ctl00_CXOUTCOME">([^<]+)<',text))
  form = {k:html.unescape(v) for k,v in re.findall('input type="hidden" name="([^"]+)" id="[^"]+" value="([^"]+)"',text)}
  form.update(__EVENTTARGET='ctl00$body$gridStudyResult$ctl0'+('3' if id=='care' else '4')+'$studyResultAttachlink',__EVENTARGUMENT='')
  out = path.with_suffix('.docx')
  try:
    if not out.exists():
      time.sleep(1)
      out.write_bytes(req.urlopen(base,parse.urlencode(form).encode(),timeout=20).read())
    doc = tree.fromstring(zipfile.ZipFile(out).read('word/document.xml'))
    print(' '.join(doc.itertext())[:1800])
  except Exception as err:
    print(err)
