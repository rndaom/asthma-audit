# Spanish and Portuguese asthma notices

Targeted check on 28 December 2026. Searches combined `asma`, `asma grave` or `asma bronquial` with `retratação`, `retractación`, `retractado`, `errata` or `fe de erratas` in indexed SciELO material, BVS records, journal archives and regulator reports. Two Latin American journal cases and one Spanish regulatory comparison met the direct notice standard. None establishes deliberate misconduct.

## Brazil — an odds ratio still outside its own interval in the indexed abstract

[PMID 26785957](https://pubmed.ncbi.nlm.nih.gov/26785957/), DOI [10.1590/S1806-37562015000004545](https://doi.org/10.1590/S1806-37562015000004545), reports an association between asthma control and overall asthma quality of life. The PubMed abstract as retrieved gives an odds ratio of 0.38 with a 95% confidence interval of 0.004–0.341. The point estimate exceeds the upper bound by 0.039. PubMed links an erratum but retains the old estimate in the results text.

The [2017 Portuguese notice on SciELO](https://new.scielo.br/j/jbpneu/a/tDtHbbmn3mBSb5yw7zzpSBj/?lang=pt), [PMID 28380193](https://pubmed.ncbi.nlm.nih.gov/28380193/), explicitly changes 0.380 to **0.038** in the abstract on page 496 and Table 4 on page 500. This reduces the odds ratio tenfold and places it inside the original bounds. The geometric midpoint of the rounded bounds, √(0.004 × 0.341) ≈ 0.0369, is consistent with the correction under a log-symmetric interval with rounding. This checks numerical plausibility only. The paper's data and model were not reanalyzed. Extractions should use the corrected value and preserve the erratum link.

## Argentina — a correction printed beneath an unrelated paper

[Asma: ayer y hoy, PMID 19452087](https://pubmed.ncbi.nlm.nih.gov/19452087/) has a correction in *Archivos Argentinos de Pediatría* 2009, 107(3), page 228. The [journal PDF, bottom of page 8](https://www.sap.org.ar/docs/publicaciones/archivosarg/2009/v107n3a06.pdf#page=8) places the notice after an unrelated nutrition article. It corrects the service from neonatology to pulmonology. PubMed links the page and displays the corrected affiliation. Excluded from quantitative findings.

## Spain — regulator report outside the Latin American count

The Spanish medicines agency's [IPT-257/V1/22032024 on tezepelumab, page 22](https://www.aemps.gob.es/medicamentosUsoHumano/informesPublicos/docs/2024/IPT-257-Tezspire-tezepelumab.pdf#page=22) records changes dated 6 February 2025. Table 1's presentation field had named dupilumab in the tezepelumab column. Other edits clarify the annualized exacerbation rate and amend references 6 and 13. This is a correction to the assessment document. It gives no evidence of trial participants receiving the wrong product or of altered event counts.

## Coverage limits

The [LILACS-filtered BVS query](https://pesquisa.bvsalud.org/portal/?lang=es&q=ti%3A%28asma%29%20AND%20db%3A%28LILACS%29%20AND%20%28retractacion%20OR%20errata%29) returned a browser verification page. An [API request](https://api.bvsalud.org/search/?q=ti%3Aasma%20AND%20db%3ALILACS&format=json) returned HTTP 403. Site-restricted web searches did not recover a usable LILACS export. A future BVS export should include Spanish and Portuguese synonyms, journal page numbers and local identifiers for matching notices that lack a DOI. SciELO and journal searches were selective, with no reliable denominator. Both journal originals have PubMed records. No exclusively LILACS-indexed paper or regional asthma-specific fraud ruling was verified in this pass.
