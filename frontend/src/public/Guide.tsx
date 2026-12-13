import {ArrowLeft,ArrowRight,X} from 'lucide-react';
export const steps=[
  ['overview','Select a hospital','Confirm the CMS Certification Number. A familiar name alone does not establish facility identity.'],
  ['overview','Review quality indicators','Read each measure with its unit and period. A missing value is not zero or evidence of poor care.'],
  ['clinical','Identify a descriptive gap','Use a difference to form a question. Public aggregate data do not establish causes or statistical significance.'],
  ['benchmark','Review the comparison cohort','Filter on documented attributes and inspect numeric coverage. These filters do not adjust clinical case mix.'],
  ['clinical','Check definitions and dates','Review the selected measure’s adjustment, population and limitations before interpreting the comparison.'],
  ['clinical','Trace the source','Open “Inspect source” to see the original published value, CSV row and distribution checksum.'],
  ['governance','Investigate an exception','Inspect an unmatched facility identifier. Quarantine protects analytics without assuming the hospital submitted incorrect data.'],
  ['improvement','Propose a test of change','Record a hypothesis, target and PDSA plan. This session draft is not an implemented intervention.'],
  ['reports','Prepare the review','Download the source-linked data or print a selected-hospital review. Keep the limitations with the finding.'],
] as const;
export default function Guide({step,setStep,close}:{step:number;setStep:(n:number)=>void;close:()=>void}){
 return <section className="cm-guide" aria-label="Guided product walkthrough"><div className="cm-guide-heading"><span className="cm-eyebrow">FIVE-MINUTE PRODUCT WALKTHROUGH</span><button className="cm-icon-button" aria-label="Close guided walkthrough" onClick={close}><X size={18}/></button></div><div className="cm-guide-body"><div className="cm-guide-number">{String(step+1).padStart(2,'0')}<small>/ 09</small></div><div><h2>{steps[step][1]}</h2><p>{steps[step][2]}</p></div><div className="cm-guide-buttons"><button className="cm-icon-button" disabled={step===0} aria-label="Previous step" onClick={()=>setStep(step-1)}><ArrowLeft size={18}/></button><button className="cm-button secondary" onClick={()=>step===8?close():setStep(step+1)}>{step===8?'Finish tour':'Next step'} <ArrowRight size={17}/></button></div></div><nav aria-label="Walkthrough steps">{steps.map((s,i)=><button key={s[1]} className={step===i?'active':''} aria-current={step===i?'step':undefined} title={s[1]} onClick={()=>setStep(i)}><span>{i+1}</span><span>{s[1]}</span></button>)}</nav></section>
}
