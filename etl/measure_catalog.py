"""Interpretation metadata, separate from CMS-published numeric observations.

Family guidance is not a replacement for measure-specific eligibility specifications.
Unknown version, denominator or uncertainty information remains explicitly unknown.
"""
from etl.registry import DOC

SOURCES = {
    'dictionary': DOC,
    'hcahps': 'https://hcahpsonline.org/globalassets/hcahps/mode-patient-mix-adjustment/october_2026_pma_web_document.pdf',
    'hrrp': 'https://www.cms.gov/medicare/quality/value-based-programs/hospital-readmissions',
    'sir': 'https://www.cdc.gov/nhsn/2022rebaseline/sir-guide.pdf',
    'hac': 'https://data.cms.gov/provider-data/topics/hospitals/linking-quality-to-payment',
    'hvbp': 'https://qualitynet.cms.gov/inpatient/hvbp/performance',
}


def catalog_entry(measure):
    m = dict(measure)
    category = m['category']
    metadata = {
        'calculation_type': 'CMS-published aggregate',
        'adjustment': 'Measure-specific; consult the linked specification. No local clinical adjustment.',
        'population': 'CMS measure-specific eligible population; not all hospital activity.',
        'denominator_guidance': 'Source sample/denominator, when provided, is preserved as text; unavailable is not zero.',
        'numerator_guidance': 'Not reconstructed from a published aggregate.',
        'uncertainty': 'Published lower/higher estimates are retained when supplied. Interval type is not inferred; no local significance test.',
        'method_version': 'Exact specification version not established from the loaded CSV; review before longitudinal comparisons.',
        'comparison_caution': 'Use the identical measure and observation period. Directory filters do not adjust clinical case mix.',
        'source_references': [{'label': 'CMS Hospital Data Dictionary', 'url': DOC}],
    }
    if category in {'Mortality', 'Readmissions', 'Complications'}:
        metadata.update(calculation_type='Published risk-standardized outcome percentage',
                        adjustment='CMS risk standardization retained as published; no patient-level model is fitted here.',
                        denominator_guidance='Eligible cases/discharges or sample as labeled by CMS. Risk-standardized percentage × denominator is not a reconstructed event count.',
                        comparison_caution='Exact population, measure and period required. CMS comparison categories are source-published; a gap to a peer mean is descriptive.')
        if m['measure_id']=='Hybrid_HWR':
            metadata['method_version']='Hybrid hospital-wide methodology; do not substitute a claims-only HWR series without specification review.'
    elif category=='Patient experience':
        metadata.update(calculation_type='CMS-published adjusted HCAHPS top-box percentage',
                        adjustment='Survey-mode and patient-mix adjustment applied by CMS; these are not raw response proportions.',
                        population='Eligible HCAHPS survey respondents under CMS survey rules.',
                        denominator_guidance='Number of Completed Surveys is survey coverage context, not a raw denominator for reconstructing adjusted top-box counts.',
                        uncertainty='No confidence interval is calculated from adjusted percentages. Survey response and completed-survey fields remain source context.',
                        method_version='October 2026 release: revised survey reporting for January–December 2025 discharges; review instrument/model changes before comparisons to earlier releases.',
                        comparison_caution='Compare the exact response category and survey period. Do not combine top-box percentages with star ratings or linear means.')
        metadata['source_references'].append({'label':'HCAHPS mode and patient-mix adjustment, October 2026','url':SOURCES['hcahps']})
    elif category=='Infections':
        metadata.update(calculation_type='Standardized infection ratio (SIR)',
                        adjustment='Observed infections divided by predicted infections under the NHSN model and specified national baseline.',
                        denominator_guidance='Predicted infections are the SIR denominator; not facility discharges. Not supplied on the selected SIR row in this extract.',
                        numerator_guidance='Observed infections are not inferred from SIR alone.',
                        method_version='Baseline/model version not established from the selected CMS SIR row; verify with the source release before cross-release comparison.',
                        comparison_caution='SIR=1 represents model expectation, not a universal current national mean. Different NHSN baselines are not directly comparable; a mean of SIRs is not a pooled infection rate.')
        metadata['source_references'].append({'label':'CDC NHSN SIR guide','url':SOURCES['sir']})
    elif category=='Readmission program':
        metadata.update(calculation_type='Excess readmission ratio (ERR)',
                        adjustment='CMS predicted readmission rate divided by expected readmission rate, under program methodology.',
                        denominator_guidance='Expected readmission rate is the ratio denominator. Number of Discharges is population context, not the ERR denominator.',
                        method_version='Retain source observation period; program fiscal year is not a field in this distribution. Do not infer it from retrieval date.',
                        comparison_caution='ERR is not a readmission percentage or payment reduction. Local directory cohorts are not CMS dual-eligible payment peer groups; FY2027 methodology changes require review.')
        metadata['source_references'].append({'label':'CMS Hospital Readmissions Reduction Program','url':SOURCES['hrrp']})
    elif category=='Hospital-acquired conditions':
        metadata.update(calculation_type='Total HAC Score: composite of available Winsorized z-scores',
                        adjustment='CMS fiscal-year program scoring; retains component risk adjustment where applicable.',
                        denominator_guidance='A program composite, not an event rate; no common patient denominator.',
                        method_version='Use the source Fiscal Year. Component measurement windows differ.',
                        comparison_caution='Negative scores are valid. Do not interpret as a percentage, PSI-90 value or independently reconstructed payment penalty.')
        metadata['source_references'].append({'label':'CMS linking quality to payment','url':SOURCES['hac']})
    elif category=='Value-based purchasing':
        metadata.update(calculation_type='Hospital VBP Total Performance Score in points',
                        adjustment='CMS fiscal-year achievement/improvement and domain scoring; not a locally risk-adjusted clinical outcome.',
                        denominator_guidance='A program score with multiple domains, not a common patient denominator.',
                        method_version='Source Fiscal Year applies; baseline/performance windows and domain eligibility vary.',
                        comparison_caution='Do not interpret TPS as a percentage, hospital star rating, or patient-level outcome. Preserve fiscal-year scoring rules.')
        metadata['source_references'].append({'label':'QualityNet Hospital VBP performance scoring','url':SOURCES['hvbp']})
    elif category=='Patient safety':
        metadata.update(calculation_type='Published PSI-90 composite',
                        adjustment='CMS/AHRQ composite and risk-adjustment methodology retained; no local re-estimation.',
                        denominator_guidance='Component-specific populations; no single locally reconstructed denominator.',
                        comparison_caution='PSI-90 is distinct from Total HAC Score. Compare the same specification and period.')
    elif category=='Timely care':
        metadata['adjustment']='Published process/timeliness measure; no local case-mix adjustment. Measure-specific exclusions remain essential.'
        if m['unit']=='minutes':
            metadata.update(calculation_type='Published median elapsed minutes',
                            denominator_guidance='Source Sample is encounter coverage context. A mean of hospital medians is not a patient-level median.',
                            comparison_caution='Use the exact OP_18 subpopulation. Psychiatric, transfer and other exclusions differ between submeasures.')
        else:
            metadata['calculation_type']='Published measure-specific process percentage'
            metadata['denominator_guidance']='Eligible source Sample/measure population when provided; do not reconstruct excluded or suppressed cases.'
    m.update(metadata)
    m['definition']=m['name']+'. '+metadata['calculation_type']+'. '+metadata['adjustment']
    return m
