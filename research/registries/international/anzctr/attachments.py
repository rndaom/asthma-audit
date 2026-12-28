from retrieve import *
import zipfile,re
def documents(name,trial):
  link='https://www.anzctr.org.au/Trial/Registration/TrialReview.aspx?id='+trial
  cookies=str(cache/(name+'cookies'))
  page=fetch(name,link,['-c',cookies]).read_text()
  for event,title in re.findall(r'__doPostBack\(&#39;([^;<>]*?studyResultAttachlink)&#39;,&#39;&#39;\)">([^<]+)</a>',page):
    f=Form()
    f.feed(page)
    f.form.update(__EVENTTARGET=event,__EVENTARGUMENT='')
    req=cache/(name+'request')
    req.write_text(p.urlencode(f.form))
    key=name+event.split('$')[3]
    try:
      doc=fetch(key,link,['-b',cookies,'--data-binary','@'+str(req)])
      print(name,title,doc.stat().st_size)
      if doc.read_bytes().startswith(b'%PDF'):
        subprocess.run(['pdftotext','-layout',str(doc),str(cache/(key+'text'))],check=True)
      if zipfile.is_zipfile(doc):
        root=ET.fromstring(zipfile.ZipFile(doc).read('word/document.xml'))
        text='\n'.join(''.join(node.itertext()) for node in root.findall('.//{*}p'))
        (cache/(key+'text')).write_text(text)
    except subprocess.CalledProcessError as error:print('download failed',error.returncode)
if __name__=='__main__':
  documents('cb','374673')
  from papers import registry
  for n,r in registry().items():
    if any(s[0]=='Basic results' for s in r['sources']):
      documents('doc'+r['id'],r['id'])
