from screen import *
import urllib.request,subprocess,time

def report(code):
  path=cache/(code+'.html')
  if not path.exists():
    time.sleep(2)
    path.write_bytes(urllib.request.urlopen('https://www.astrazenecaclinicaltrials.com/study/'+code+'/',timeout=40).read())
  links=[html.unescape(html.unescape(s)) for s in re.findall(r'href="(https://filehosting-v2.pharmacm.com/[^"]+)"',path.read_text())]
  declared=re.findall(r'"Url":"(https://filehosting-v2.pharmacm.com/[^"]+)"',path.read_text())
  links=[html.unescape(json.loads('"'+u+'"')) for u in declared] or links
  for u in links:
    if '.pdf' not in u.lower():continue
    print(u,flush=True)
    pdf=cache/(code+'.pdf')
    if not pdf.exists():
      time.sleep(2)
      raw=urllib.request.urlopen(u,timeout=50).read(6000000)
      assert raw.startswith(b'%PDF') and len(raw)<6000000
      pdf.write_bytes(raw)
    subprocess.run(['pdftotext','-layout',str(pdf),str(cache/code)],check=True)
    break
if __name__=='__main__':
  for code in ['D5890L00009','D5890L00008','D5890L00014','D5890C00002','D5890C00018']:
    try:report(code)
    except Exception as e:print(code,e)
