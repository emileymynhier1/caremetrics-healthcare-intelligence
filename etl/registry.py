"""Explicit supported measure semantics. Unknown indicators stay in immutable raw storage."""
DOC='https://data.cms.gov/provider-data/sites/default/files/data_dictionaries/hospital/HOSPITAL_Data_Dictionary.pdf'
HCAHPS=['H_COMP_1_A_P','H_COMP_2_A_P','H_COMP_3_A_P','H_COMP_5_A_P','H_COMP_6_Y_P','H_COMP_8_A_P','H_COMP_9_A_P','H_CLEAN_HSP_A_P','H_HSP_RATING_9_10','H_RECMND_DY','H_CARE_STAY_Y_D_P']
READMISSIONS = frozenset('READM_30_'+c for c in ('AMI','CABG','COPD','HF','HIP_KNEE','PN'))
PROGRAMS = frozenset(m.replace('_','-')+'-HRRP' for m in READMISSIONS)
INFECTIONS = frozenset(f'HAI_{i}_SIR' for i in range(1,7))
MORTALITY = frozenset('MORT_30_'+c for c in ('AMI','CABG','COPD','HF','PN','STK'))
def semantics(mid):
    cat,unit,direction,lo,hi=None,None,'lower',0,None
    if mid in MORTALITY:cat,unit,hi='Mortality','%',100
    elif mid=='COMP_HIP_KNEE':cat,unit,hi='Complications','%',100
    elif mid=='PSI_90_SAFETY':cat,unit='Patient safety','composite'
    elif mid in READMISSIONS or mid=='Hybrid_HWR':cat,unit,hi='Readmissions','%',100
    elif mid in INFECTIONS:cat,unit='Infections','SIR'
    elif mid in HCAHPS:cat,unit,direction,hi='Patient experience','%','higher',100
    elif mid in ['OP_18a','OP_18b','OP_18c','OP_18d']:cat,unit='Timely care','minutes'
    elif mid=='OP_22':cat,unit,hi='Timely care','%',100
    elif mid in ['SEP_1','OP_23','OP_29','IMM_3']:cat,unit,direction,hi='Timely care','%','higher',100
    elif mid in PROGRAMS:cat,unit='Readmission program','ERR'
    elif mid=='HVBP_TPS':cat,unit,direction,hi='Value-based purchasing','points','higher',100
    elif mid=='HAC_TOTAL':cat,unit,lo='Hospital-acquired conditions','z-score',None
    if cat is None:return None
    return {'category':cat,'unit':unit,'direction':direction,'minimum':lo,'maximum':hi}
