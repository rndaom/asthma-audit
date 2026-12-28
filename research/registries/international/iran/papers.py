from fetch import fetch,cache
from html import unescape
import re
for pmc in ['5074739','9623269','11980050','9905411','6387530','7885004','5304961','7210571','10277392']:
 s=fetch('PMC'+pmc,'https://pmc.ncbi.nlm.nih.gov/articles/PMC'+pmc+'/')
 s=re.sub(r'</(?:p|tr|h[1-6])>','\n',re.sub(r'\s+',' ',s))
 clean=unescape(re.sub('<[^>]*>',' ',s))
 (cache/(pmc+'.txt')).write_text(re.sub('[ \t]+',' ',clean))
 print(pmc,len(clean),flush=True)
