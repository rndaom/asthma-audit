from pathlib import Path
import re,time,html,sys,subprocess,urllib.parse
cache=Path('scratch')
cache.mkdir(exist_ok=True)
def fields(s):
 return dict((html.unescape(k),html.unescape(v)) for k,v in re.findall(r'<input type="hidden" name="([^"]*)"[^>]*?value="([^"]*)"',s))
def search(name,query):
 if not re.fullmatch(r'[A-Za-z0-9_-]+',name):raise ValueError('Expected a cache name without a path')
 if (cache/(name+'.csv')).exists():return
 root='https://trialsearch.who.int/'
 jar=cache/(name+'.cookies')
 def page(url,path,data=None):
  time.sleep(3)
  args=['curl','-sSL','--max-time','1200','-b',jar,'-c',jar,'-o',path,'-w','%{http_code} %{content_type} %{size_download}']
  if data is not None:args+=['--data-binary','@-','-e',url]
  print(subprocess.check_output(args+[url],input=urllib.parse.urlencode(data).encode() if data else None),flush=True)
  return path.read_bytes()
 url=root+('?query='+urllib.parse.quote(query) if name=='base' else '')
 s=page(url,cache/name).decode()
 if name!='base':
  s=page(root,cache/(name+'-search'),dict(fields(s),TextBox1=query,Button1='Search')).decode()
 print(url,re.findall('([0-9,]+ records for .*?)</font>',s),flush=True)
 if 'Export to CSV' not in s:return
 data=fields(s)
 data.update(DropDownList1='10',Button7='Export to CSV')
 dest=cache/(name+'.download')
 r=page(url,dest,data)
 print(r[:200],flush=True)
 if b'<html' not in r[:400] and len(r)>500:dest.rename(cache/(name+'.csv'))
if __name__=='__main__':search(*sys.argv[1:])
