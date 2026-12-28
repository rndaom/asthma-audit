from documents import *
cases={
'2006-005677-22':('25907171','Synopsis Tables S2–S3','5083 enrolled minus 502 without diary gives 4581. The regimen counts 119+3106+1355=4580 omit one patient on a different dose per S2 footnote. Median daily inhalations 2.11, 2.14 and 4.05 agree. US actual 5137 differs from sponsor enrollment by 54.'),
'2017-002336-17':('38587241','Secondary readmission due to asthma or COPD','15/2508=0.598% and 16/2512=0.637%, both 0.6% per abstract. HR 0.937 (0.463–1.894) p=.855. Combined endpoint in MI population.'),
'2004-004905-11':('17905575','DE and ES E.5.1, EU primary, abstract','Both protocols and US primary specify time to first severe exacerbation. EU groups it with event count. Cox HR .82 (.63–1.05) p=.12 matches paper despite risk ratio label. Count RR .79 (.63–.99) p=.039 matches significant secondary count. 2304 analyzed vs 2309 randomized in abstract.'),
'2004-000679-32':('','FI E.5.1, EU primary, sponsor synopsis S1–S2','58/921 vs 73/914. Cox HR .79 (.56–1.12) p=.189. Sponsor 931+923 randomized vs 921+914 analyzed, difference 19. US enrollment 1900 lacks actual flag. No direct journal match in linked set.'),
'2007-001633-34':('21196104','FLT3503 synopsis pp 2, 4, 6–8, 12–13','Allocation error led to restart. 1667 enrolled, 1077 randomized, 620 in restarted ITT per abstract. PP difference .060 L (−.059 to .180), ITT .079 (−.032 to .190), both lower bounds exceed −.2. Full safety n=1077.'),
'2011-001062-18':('28838980','Primary dose response row, abstract','US n=1043 vs worldwide 1058=782+139+137 per abstract. Maximum .1122 L rounds to .112 as reported. Registry 2 mg bid .0027 L with upper 10.1113 L contrasts with adjacent limits <.23 L. No primary test in EU structured field vs dose-response p=.0035 in paper. Unresolved limit.'),
'2004-001107-36':('19769705','EU primary and secondary exacerbations, paper Fig 1 and Table 2','Both sources 12 vs 19 affected. Primary Cox p=.2347 vs .75. Secondary Poisson p=.0029 vs .09. See SALTO.md.'),
'2005-000532-25':('','Primary time to first severe exacerbation','46/497 vs 61/498. Cox HR .728 (.495–1.071) p=.107. US 1000 untyped vs 995 analyzed. No direct journal match in linked set.'),
'2005-001242-17':('21839625','HU E.5.1, M1-207 synopsis Efficacy results, abstract','Composite lack of improvement or severe exacerbation one-sided p=.6105 ends confirmatory testing. Exacerbation alone is secondary in HU. Abstract time to first p=.786, pooled rates p=.03. Exploratory claim, different contrasts.'),
'2010-023281-47':('25088067','Attachment journal article abstract','ITT 754. PEF difference −1.84 L/min (−6.73 to 3.05) lower bound above −15. Registry attachment is the same publication, no independent replication.'),
'2010-018621-19':('27115376','MT-04 synopsis Conclusion and primary analysis','Time to moderate/severe exacerbation, 12DU HR .69 p=.0271, 6DU .72 p=.0447 in table vs .0477 in conclusion. HRs agree with publication. Observed-case .66 and .69 are separate.'),
'2018-003548-22':('','PERSEA synopsis p. 11 primary exacerbation rate','50 mg vs placebo rate ratio 1.03 (.68–1.57) p=.884. 25 mg 1.21 p=.376, 10 mg .97 p=.908. Negative overall, distinguish subgroup effects. No direct match in linked set.'),
'2008-000401-11':('','Primary ITT pre-dose FEV1 Arm A vs B','170+166+175+170=681 analyzed vs US 783. A−B raw .29−.39=−.10 L, adjusted −.109 (−.2 to −.017) consistent. No inference of noninferiority from zero. No direct match in linked set.'),
'2004-000825-31':('','M1-206 synopsis pp 7–8 and Conclusions','160 µg PP FEV1 −.026 L (−.079 to .027) meets −.10 margin. 80 µg −.055 (−.108 to −.003) misses by .008, one-sided p=.0485 above .025. Later tests exploratory. No direct match in linked set.')}
if __name__=='__main__':
  out=writer('priority','eudract nct US_enrollment pmid locator review EU_results attachment PubMed')
  assert set(cases)=={e for _,_,e in targets()}
  for size,n,e in targets():
    pm,loc,note=cases[e]
    out.writerow([e,n,size,pm,loc,note,root+'trial/'+e+'/results','|'.join(a for a,b in attachments(e)),'https://pubmed.ncbi.nlm.nih.gov/'+pm+'/' if pm else ''])
