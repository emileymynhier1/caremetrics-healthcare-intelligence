import {describe,it,expect} from 'vitest';
import {cohort,coverage} from './data';
import {defaultFilters} from './Comparison';
import type {Catalog,Fact,Hospital} from './types';
import catalogData from '../../public/data/catalog.json';
import packed from '../../public/data/performance.json';
const catalog=catalogData as unknown as Catalog;
const facts=packed.rows.map(values=>Object.fromEntries(packed.columns.map((key,i)=>[key,values[i]])) as Fact);
describe('Public snapshot analytical parity',()=>{
 it('reproduces the independently verified California HF mean and denominator',()=>{const result=cohort(catalog.hospitals,facts,defaultFilters,'050133','READM_30_HF','2023-07-01_2025-06-30');expect(result.n).toBe(273);expect(result.mean).toBeCloseTo(21.41025641025641,10);expect(result.records.some(r=>r.ccn==='050133')).toBe(true)});
 it('keeps a real zero in numeric coverage and averages',()=>{const sample=[{ccn:'x',measure_id:'m',period_id:'p',value:0},{ccn:'y',measure_id:'m',period_id:'p',value:null}] as Fact[];const hs=[{ccn:'x',profile_reviews:[]},{ccn:'y',profile_reviews:[]}] as unknown as Hospital[];const result=cohort(hs,sample,defaultFilters,'x','m','p');expect(result.n).toBe(1);expect(result.mean).toBe(0);expect(result.missing).toBe(1);expect(coverage(sample).get('x')).toBe(100)});
 it('excludes only the selected hospital for a sensitivity comparison',()=>{const result=cohort(catalog.hospitals,facts,{...defaultFilters,exclude_selected:true},'050133','READM_30_HF','2023-07-01_2025-06-30');expect(result.n).toBe(272);expect(result.mean).toBeCloseTo((21.41025641025641*273-22)/272,10)});
 it('does not use a disputed ownership attribute to assign a peer cohort',()=>{const result=cohort(catalog.hospitals,facts,{...defaultFilters,ownership:'Government - Federal'},'050133','READM_30_HF','2023-07-01_2025-06-30');expect(result.hospitals.some(h=>h.ccn==='050133')).toBe(false)});
 it('never substitutes a different reporting period',()=>{const result=cohort(catalog.hospitals,facts,defaultFilters,'050133','READM_30_HF','FY2026');expect(result.n).toBe(0);expect(result.mean).toBe(null)});
});
