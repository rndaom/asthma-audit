"""Review the attachment descriptions of papers selected by article topic."""
import csv,time,urllib.request as u,xml.etree.ElementTree as ET
from pathlib import Path
from collections import defaultdict
from itertools import groupby

selected = [77,82,150,325,389,254,191,457,428,22,21,240,94,246,67,176,404,470,112,9,153,88,176,201,423,465,43,44,1,8,11,15,19,53,75,76,86,90,91,93,174,180,190,200,206,209,210,213,216,221,222,249,266,289,303,323,324,337,387,388,398,412,440,447,459,479,480,481,484]
if __name__=='__main__':
    root=Path('scratch')
    root.mkdir(exist_ok=True)
    rows=list(csv.DictReader(open('batch.csv')))
    for i in dict.fromkeys(selected):
        prefix=rows[i-1]['key'].split('/')[0]
        path=root/f'{i}.txt'
        if path.exists():continue
        time.sleep(1.2)
        try:
            with u.urlopen(f'https://pmc-oa-opendata.s3.amazonaws.com/{prefix}/{prefix}.xml',timeout=14) as response:
                blob=response.read(4000000)
            if b'<!ENTITY' in blob:raise ValueError('unsupported')
            xml=ET.fromstring(blob)
            with path.open('w') as f:
                for tag in xml.findall('.//supplementary-material'):
                    names=[e.get('{http://www.w3.org/1999/xlink}href','') for e in tag.iter() if e.get('{http://www.w3.org/1999/xlink}href')]
                    print(i,names,' '.join(' '.join(tag.itertext()).split())[:210],file=f)
        except Exception as e:print(i,type(e).__name__,flush=True)
