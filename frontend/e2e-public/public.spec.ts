import {test,expect} from '@playwright/test';
test('landing shows verified scope and opens a read-only workspace',async({page})=>{
 const writes:string[]=[],api:string[]=[];page.on('request',r=>{if(!['GET','HEAD'].includes(r.method()))writes.push(r.url());if(new URL(r.url()).pathname.startsWith('/api'))api.push(r.url())});
 await page.goto('./');await expect(page.getByText('213,857',{exact:true})).toBeVisible();await page.getByRole('button',{name:'Explore the platform',exact:true}).click();await expect(page.getByRole('heading',{name:'Quality overview',exact:true})).toBeVisible();await expect(page.getByLabel('Hospital',{exact:true}).locator('option')).toHaveCount(336);
 await page.getByLabel('Hospital',{exact:true}).selectOption('050335');await expect(page.locator('.cm-metric').first()).toContainText('19.6');expect(writes).toEqual([]);expect(api).toEqual([]);
});
test('clinical comparisons reconcile and disputed profile filters are disclosed',async({page})=>{
 await page.goto('./#/clinical');await expect(page.getByText('Selected cohort · unweighted mean')).toBeVisible();await expect(page.locator('.cm-bar-chart')).toContainText('21.41');await expect(page.locator('.cm-cohort-summary')).toContainText('Numeric n: 273');await page.getByLabel('Exclude selected hospital').check();await expect(page.locator('.cm-cohort-summary')).toContainText('Numeric n: 272');await page.getByLabel('Ownership',{exact:true}).selectOption('Government - Federal');await expect(page.locator('.cm-comparison-readout')).toContainText('Excluded');await page.getByRole('button',{name:'Inspect source',exact:true}).click();await expect(page.getByRole('dialog')).toContainText('SHA-256');await expect(page.getByRole('dialog')).toContainText('22');await page.keyboard.press('Escape');await expect(page.getByRole('dialog')).not.toBeVisible();
});
test('patient experience exposes adjustment and a missing period never becomes zero',async({page})=>{
 await page.goto('./#/overview');await page.getByRole('button',{name:'Patient experience',exact:true}).click();await expect(page.locator('#measure-definition')).toContainText('Survey-mode and patient-mix adjustment');await page.getByLabel('Reporting period',{exact:true}).selectOption('FY2026');await expect(page.getByRole('heading',{name:'No supported row for this selection'})).toBeVisible();
});
test('governance investigates original source fields and directory discrepancies',async({page})=>{
 await page.goto('./#/governance');await expect(page.getByText('Preserve conflicting evidence.',{exact:true})).toBeVisible();await expect(page.getByText(/loaded CMS directory reports Government/)).toBeVisible();await page.getByRole('button',{name:'Investigate',exact:true}).first().click();await expect(page.getByRole('dialog')).toContainText('Facility CCN not found');await page.getByText('Original source fields',{exact:true}).click();await expect(page.getByRole('dialog')).toContainText('Facility ID');
});
test('all nine guide steps are directly accessible and proposal remains session-only',async({page})=>{
 await page.goto('./');await page.getByRole('button',{name:'Take the five-minute tour'}).click();const guide=page.getByRole('navigation',{name:'Walkthrough steps'});await expect(guide.getByRole('button')).toHaveCount(9);
 for(let i=0;i<9;i++){await guide.getByRole('button').nth(i).click();await expect(guide.getByRole('button').nth(i)).toHaveAttribute('aria-current','step')}
 await guide.getByRole('button').nth(7).click();await page.getByLabel('Initiative title',{exact:true}).fill('Review care-transition documentation');await page.getByLabel('Proposed target (%)',{exact:true}).fill('21.5');await page.getByLabel('Hypothesis / additional evidence needed').fill('Hypothesis only: examine local aggregate follow-up completion and measure eligibility.');await page.getByLabel('Plan–Do–Study–Act proposal').fill('Plan a small documentation audit; study follow-up completion and unplanned return visits with an appropriate clinical lead.');await page.getByRole('button',{name:'Prepare session draft'}).click();await expect(page.getByRole('status')).toContainText('Session draft prepared');await guide.getByRole('button').nth(8).click();await expect(page.locator('.cm-print-report')).toContainText('Review care-transition documentation');await page.reload();await expect(page.locator('.cm-print-report')).not.toContainText('Review care-transition documentation');
});
test('report links and hospital CSV download work',async({page,request})=>{
 await page.goto('./#/reports');await expect(page.getByRole('button',{name:'Download hospital data'})).toBeVisible();const event=page.waitForEvent('download');await page.getByRole('button',{name:'Download hospital data'}).click();expect((await event).suggestedFilename()).toBe('caremetrics-050133.csv');for(const href of await page.locator('.cm-download-grid a').evaluateAll(a=>a.map(x=>(x as HTMLAnchorElement).href))){const response=await request.get(href);expect(response.ok()).toBe(true);expect((await response.body()).length).toBeGreaterThan(1000)}
});
test('mobile layout and keyboard controls remain usable',async({page})=>{
 await page.setViewportSize({width:390,height:844});await page.goto('./');await page.getByRole('button',{name:'Explore the platform',exact:true}).click();await expect(page.getByLabel('Hospital',{exact:true})).toBeVisible();expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBe(390);await page.getByRole('button',{name:'Clinical quality',exact:true}).click();await expect(page.getByRole('button',{name:'Inspect source'})).toBeVisible();expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBe(390);await page.getByRole('button',{name:'Inspect source'}).focus();await page.keyboard.press('Enter');await expect(page.getByRole('dialog')).toBeVisible();await page.keyboard.press('Escape');await expect(page.getByRole('dialog')).not.toBeVisible();
});
test('corrupted snapshot fails closed with a retry state',async({page})=>{
 await page.route('**/data/performance.json',route=>route.fulfill({status:200,contentType:'application/json',body:'{"columns":[],"rows":[]}'}));await page.goto('./#/overview');await expect(page.getByRole('alert')).toContainText('integrity check failed');await expect(page.getByRole('button',{name:'Retry snapshot'})).toBeVisible();await expect(page.getByLabel('Hospital',{exact:true})).not.toBeVisible();
});
test('synthetic operational scenario preserves denominators and rejects invalid rows',async({page})=>{
 await page.goto('./#/operations');await expect(page.getByText('4,303',{exact:true})).toBeVisible();
 await expect(page.locator('.cm-report-values')).toContainText('65.2 min');
 await page.getByLabel('Arrival shift',{exact:true}).selectOption('synthetic-night');
 await expect(page.locator('.cm-report-values')).toContainText('26.9 min');await expect(page.locator('.cm-report-values')).toContainText('414');
 await expect(page.locator('.cm-comparison-readout')).toContainText('21 / 435');
 await expect(page.getByLabel('Hospital',{exact:true})).not.toBeVisible();
 await page.getByText('Inspect rejected synthetic records',{exact:true}).click();
 await expect(page.locator('details').filter({has:page.locator('summary',{hasText:'Inspect rejected synthetic records'})}).locator('tbody > tr')).toHaveCount(29);
 await page.getByText('Daily arrivals and rolling-window denominator',{exact:true}).click();await expect(page.getByText('2026-01-01',{exact:true})).toBeVisible();
});
test('interoperability fixture selection exposes successful and rejected recorded runs',async({page})=>{
 const writes:string[]=[];page.on('request',r=>{if(!['GET','HEAD'].includes(r.method()))writes.push(r.url())});
 await page.goto('./#/interoperability');await expect(page.getByRole('status')).toContainText('one linked observation stored');
 await page.getByLabel('Executed fixture',{exact:true}).selectOption('invalid_unit');await expect(page.getByRole('status')).toContainText('Unsupported LOINC/UCUM pairing');
 await page.getByLabel('Executed fixture',{exact:true}).selectOption('invalid_timestamp');await expect(page.getByRole('status')).toContainText('day is out of range');
 await page.getByLabel('Executed fixture',{exact:true}).selectOption('conflicting_replay');await expect(page.getByRole('status')).toContainText('Conflicting replay');
 await expect(page.locator('.cm-interop-columns')).toContainText('"accepted_observations": 1');expect(writes).toEqual([]);
});
test('browser history keeps clinical and experience selections valid',async({page})=>{
 await page.goto('./#/clinical');await expect(page.getByLabel('Measure',{exact:true})).toHaveValue('READM_30_HF');
 await page.getByRole('button',{name:'Patient experience',exact:true}).click();await expect(page.getByLabel('Measure',{exact:true})).toHaveValue('H_HSP_RATING_9_10');
 await page.goBack();await expect(page.getByLabel('Measure',{exact:true})).toHaveValue('READM_30_HF');
 await page.goForward();await expect(page.getByLabel('Measure',{exact:true})).toHaveValue('H_HSP_RATING_9_10');
});

test('keyboard hospital selection and empty results retain an explicit period',async({page})=>{
 await page.goto('./#/overview');
 const hospital=page.getByLabel('Hospital',{exact:true});
 await hospital.focus();
 await page.keyboard.type('ENLOE');
 await expect(hospital).toHaveValue('050039');
 await hospital.selectOption('050133');
 const period=page.getByLabel('Reporting period',{exact:true});
 await period.selectOption('FY2026');
 await page.locator('.cm-metric').first().click();
 await expect(period).toHaveValue('FY2026');
 await expect(page.locator('.cm-empty')).toBeVisible();
 await page.getByLabel('Measure',{exact:true}).selectOption('MORT_30_HF');
 await expect(period).toHaveValue('FY2026');
 await expect(page.locator('.cm-bar-chart')).toHaveCount(0);
 await period.selectOption('');
 await expect(page.locator('.cm-bar-chart')).toBeVisible();
});
