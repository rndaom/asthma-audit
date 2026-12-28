"""Compute exclusion bounds from the four posted aggregate records."""
import json
from pathlib import Path

for nct,efficacy in [('NCT01431950',[108,111]), ('NCT01436071',[111,111]),
                     ('NCT01479621',None), ('NCT01576718',None)]:
  record=json.loads(Path('../scratch',nct+'.json').read_bytes())['resultsSection']
  flow=record['participantFlowModule']['periods'][-1]['milestones']
  outcomes=record['outcomeMeasuresModule']['outcomeMeasures']
  def counts(index):
    return [int(x['value']) for x in outcomes[index-1]['denoms'][0]['counts']]
  if efficacy:
    # FFA114496 Table 5 and FFA115283 Table 4 provide the two efficacy populations.
    dosed=[int(x['numSubjects']) for x in flow[int(nct=='NCT01436071')]['achievements']]
    print(nct,'site', [a-b for a,b in zip(dosed,efficacy)],'other omissions',sum(efficacy)-sum(counts(1)))
  else:
    full=[int(x['numSubjects']) for x in flow[2]['achievements'][1:]]
    first=11 if nct=='NCT01479621' else 12
    included=[max(x) for x in zip(*(counts(i) for i in range(first,first+3)))]
    gaps=[a-b for a,b in zip(full,included)]
    assert counts(1)[:-1]==counts(first)[:-1]
    print(nct,'primary',sum(counts(1)),'all arms FEV1',sum(counts(first)),
          'FAS',sum(full),'maximum omitted from all three outcomes',gaps,sum(gaps))
