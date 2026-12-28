from bridge import read,writer
confirmed={
 '07270894':'Explicit WHO secondary identifier and title. See EU protocol E.5.1.',
 '37115189':'WHO directly names NCT00306163, protocol BY9010/NL101.',
 '80109258':'WHO directly names NCT01134835.',
 '54378178':'WHO directly names NCT00200928.',
 '03556343':'CT secondary identifier, MASCOT. See checks.csv.',
 '10376144':'Accurx text message study. See ../../unlinked/README.md.',
 '17142179':'Explicit ISRCTN domain plus eight-digit ID in CT.',
 '21576805':'ETH47-201 in both records. UK deferred detail.',
 '23560818':'PMID 24289059 and three follow-ups co-indexed. New Medicine Service.',
 '26944158':'CT secondary identifier and shared EudraCT number.',
 '37687716':'PROBIT cohort. PMID 23471837. Multiple follow-ups.',
 '46346208':'LASER. Same start month and title. 240 randomized.',
 '46960773':'WHO secondary identifiers NCT and EudraCT. EU results.',
 '58726678':'ISRCTN used as CT organization ID. Quebec study.',
 '60465402':'WHO lists CT identifier directly. Short CT secondary ID alone insufficient.',
 '90986892':'WHO secondary ID and PMID 35257874 match. Registry target differs.'
}
probable={
 '49849003':'Distinctive Arg/Arg-16 title and Dundee institution. Enrollment differs, target 120 vs CT actual 64.',
 '90016959':'Same title, King’s College London and target 40 in registry mirror. Start months differ.',

 '14530971':'Same 14 primary measures, start day and 72 participants. Both registered after start.',
 '15115094':'Specific GSK compound, design, title and June 2022 start. Target 68 vs CT actual 48.',
 '99085436':'Same title, October 2023 and week 24 ACQ-6. Target 98 vs CT actual 18.',
}
reject={
 '12352714':'PMID 19336497 predates 2010 CT start. Different trial.',
 '12455871':'PMIDs 35121633 and 35932889 precede November 2022 CT start.',
 '14254740':'EAT and LEAP combined in PMID 36521802. Distinct trials.',
 '15513131':'PMID 27836009 phase IV protocol indexed to UK study, CT phase II French GOLDEN ended 2014.',
 '79864465':'PMID 19620163 predates 2019 CT start by a decade.',
 '81456894':'MAGNETIC UK 508 precedes Thai trial of 40. Different comparators.',
 '88318003':'PMID 29248433 predates 2023 trial. BREATHE enrolled 655, CT 40.'
}
out=writer('ct-review','ISRCTN NCT status evidence registry CT')
rows=read('bridge.csv')
for r in rows:
  key=r['ISRCTN'][6:]
  ns=list(filter(bool,r['CT_candidates'].split('|')))
  if key=='14254740':ns.append('NCT00329784')
  for n in ns:
    state='unresolved'
    reason='Check individual identifiers and study dates before merging'
    if key=='07270894' and n=='NCT02571660':
      state,reason='reject','PMID 25724847 adult London trial predates pediatric CT trial beginning November 2015.'
    elif len(ns)==1 or key=='07270894':
      for name,labels in [('linked',confirmed),('probable',probable),('reject',reject)]:
        if key in labels:state,reason=name,labels[key]
    out.writerow([r['ISRCTN'],n,state,reason,'https://www.isrctn.com/'+r['ISRCTN'],'https://clinicaltrials.gov/study/'+n])
