import {test,expect} from '@playwright/test';
test('executive metrics trace to a source record and filters work',async({page})=>{await page.goto('/');await expect(page.getByRole('button',{name:/Heart failure readmissions 22%/})).toBeVisible();await page.getByRole('button',{name:/Heart failure readmissions 22%/}).click();await expect(page.getByRole('dialog')).toContainText('Published result');await expect(page.getByRole('dialog')).toContainText('SHA-256');await page.getByRole('button',{name:'Close details'}).click();await page.screenshot({path:'../screenshots/executive-overview.png',animations:'disabled',timeout:10000});await page.getByLabel('Search measures').fill('READM_30_HF');await expect(page.locator('tbody tr')).toHaveCount(1)});
test('clinical benchmarking uses comparable periods',async({page})=>{await page.goto('/');await page.getByRole('button',{name:'Clinical quality',exact:true}).click();await expect(page.locator('.compare-metrics')).toContainText('21.41');await expect(page.getByText('273 numeric facilities · Unweighted')).toBeVisible();await page.screenshot({path:'../screenshots/clinical-benchmarking.png'});await page.getByLabel('Comparison cohort').selectOption('selected');await expect(page.getByLabel('Peer CMS Certification Numbers')).toBeVisible()});
test('governance record exposes failed rule and original fields',async({page})=>{await page.goto('/');await page.getByRole('button',{name:'Data governance',exact:true}).click();await page.getByLabel('Severity').selectOption('error');await page.getByRole('button',{name:'foreign_key',exact:true}).first().click();await expect(page.getByRole('dialog')).toContainText('Facility CCN not found');await page.getByText('Original source fields',{exact:true}).click();await expect(page.getByRole('dialog')).toContainText('Facility ID');await page.screenshot({path:'../screenshots/governance-investigation.png'})});
test('synthetic interoperability success and failure paths',async({page})=>{await page.goto('/');await page.getByRole('button',{name:'Interoperability lab',exact:true}).click();await expect(page.locator('#fhir')).toContainText('');await expect(page.locator('#fhir')).toHaveValue(/synthetic-patient/);await page.getByRole('button',{name:'Validate and map'}).click();await expect(page.getByText('Scoped checks passed',{exact:true})).toBeVisible();await page.locator('#fhir').fill('{"resourceType":"Patient"}');await page.getByRole('button',{name:'Validate and map'}).click();await expect(page.getByText('Validation failed',{exact:true})).toBeVisible()});
test('report downloads and executive role restriction',async({page})=>{await page.goto('/');await page.getByRole('button',{name:'Reporting center',exact:true}).click();const download=page.waitForEvent('download');await page.getByRole('button',{name:'Download PDF',exact:true}).first().click();expect((await download).suggestedFilename()).toContain('.pdf');await page.getByLabel('Demonstration role').selectOption('executive');await page.getByRole('button',{name:'Improvement workbench',exact:true}).click();await expect(page.getByRole('button',{name:'Save initiative'})).toBeDisabled()});
test('mobile navigation and page width remain usable', async ({page}) => {
  await page.setViewportSize({width: 390, height: 844});
  await page.goto('/');
  await expect(page.getByRole('heading', {name: 'Executive overview', exact: true})).toBeVisible();
  await page.getByRole('button', {name: 'Patient experience', exact: true}).click();
  await expect(page.getByRole('heading', {name: 'Patient experience', exact: true})).toBeVisible();
  // Measure the populated comparison, including the chart loaded on demand.
  const metrics = page.locator('.compare-metrics');
  await expect(metrics.locator('strong')).toHaveText(['57 %', '67.462', '72']);
  await expect(metrics).toContainText('299 numeric facilities');
  await expect(page.getByRole('heading', {name: 'Facility distribution'})).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);
  await page.locator('.panel').filter({has: metrics}).screenshot({
    path: '../screenshots/mobile.png', animations: 'disabled'
  });
});
test('quality improvement persists a proposed PDSA workflow',async({page})=>{
 await page.goto('/');await page.getByRole('button',{name:'Improvement workbench',exact:true}).click();
 await expect(page.getByText('Published baseline',{exact:false}).first()).toContainText('22');
 const title='Demonstration: transition review '+Date.now();
 await page.getByLabel('Initiative title').fill(title);await page.getByLabel('Proposed target').fill('21.5');
 await page.getByLabel('Hypothesis / potential contributing factors').fill('Hypothesis only: investigate whether follow-up documentation warrants a prospective process review.');
 await page.getByLabel('Add action / milestone').fill('Review the published measure specification');await page.getByLabel('Plan',{exact:true}).fill('Document a proposed aggregate process review.');
 await page.getByRole('button',{name:'Save initiative',exact:true}).click();await expect(page.getByRole('heading',{name:title,exact:true})).toBeVisible();
 await page.reload();await page.getByRole('button',{name:'Improvement workbench',exact:true}).click();await expect(page.getByRole('heading',{name:title,exact:true})).toBeVisible();
 await page.screenshot({path:'../screenshots/improvement-workbench.png',animations:'disabled'});
});
test('administration and hospital benchmarking navigation work',async({page})=>{
 await page.goto('/');await page.getByRole('button',{name:'Hospital benchmarking',exact:true}).click();await expect(page.getByRole('heading',{name:'Peer comparison',exact:true})).toBeVisible();
 await page.getByLabel('Demonstration role').selectOption('administrator');await page.getByRole('button',{name:'Administration',exact:true}).click();
 await expect(page.getByRole('heading',{name:'Audit activity',exact:true})).toBeVisible();await expect(page.getByRole('button',{name:'Register schedule'})).toBeEnabled();
});
