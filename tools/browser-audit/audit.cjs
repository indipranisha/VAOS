'use strict';
const {chromium} = require('playwright-core');
const {AxeBuilder} = require('@axe-core/playwright');
const fs = require('node:fs');
const path = require('node:path');
const routes = ['/','/settings','/detection','/training','/training/activity','/datasets','/video-review','/projects','/statistics','/tracking','/about','/hardware','/api-explorer'];
async function main() {
  const base = process.env.VAOS_RELEASE_BASE_URL;
  if (!base || !['127.0.0.1','localhost','[::1]'].includes(new URL(base).hostname)) throw Error('Provide an isolated loopback VAOS_RELEASE_BASE_URL.');
  const password = fs.readFileSync(process.env.VAOS_RELEASE_PASSWORD_FILE, 'utf8').trim();
  const output = process.env.VAOS_UI_ARTIFACT_DIR || '/tmp/vaos-browser-audit';
  fs.mkdirSync(output, {recursive:true});
  const browser = await chromium.launch({executablePath:process.env.VAOS_UI_BROWSER_EXECUTABLE || undefined, headless:true, args:['--disable-gpu','--disable-gpu-compositing','--disable-software-rasterizer']});
  const context = await browser.newContext({viewport:{width:1440,height:900}});
  const page = await context.newPage();
  const errors = [], failures = [], results = [], links = new Set();
  page.on('pageerror', error => errors.push(error.message));
  try {
    await page.goto(base + '/login');
    await page.fill('#login-password', password);
    await page.click('button[type=submit]');
    await page.waitForURL(base + '/');
    for (const theme of ['dark','light']) {
      await page.evaluate(mode => {for(const key of ['vaosTheme','vaosTrainingTheme','vaos-theme']) localStorage.setItem(key,mode);}, theme);
      for (const width of [1440,390]) {
        await page.setViewportSize({width,height:900});
        for (const route of routes) {
          const response = await page.goto(base + route, {waitUntil:'domcontentloaded'});
          if (!response || response.status() !== 200 || page.url().includes('/login')) throw Error('Page failed to open: ' + route);
          await page.waitForTimeout(900); // settle theme styles and asynchronous initial content
          for (const href of await page.locator('a[href]').evaluateAll(a => a.map(x => x.getAttribute('href')))) links.add(href);
          const missingFragments = await page.locator('a[href^="#"]').evaluateAll(anchors => anchors.map(a => a.getAttribute('href')).filter(href => href.length > 1 && !document.getElementById(decodeURIComponent(href.slice(1)))));
          if (missingFragments.length) failures.push({route,missingFragments});
          const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
          const axe = await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa']).analyze();
          const violations = axe.violations.map(v => ({id:v.id, impact:v.impact, targets:v.nodes.map(n=>n.target)}));
          results.push({theme,width,route,overflow,violations});
          if (overflow > 2 || violations.length) failures.push({theme,width,route,overflow,violations});
        }
      }
    }
    const localLinks=[];
    for (const href of links) {
      if (!href || /^(?:#|mailto:|javascript:|https?:\/\/)/i.test(href)) continue;
      const target = new URL(href,base), response = await context.request.get(target.href);
      const status = response.status();
      localLinks.push({href,status});
      if (target.hash && /text\/html/i.test(response.headers()['content-type'] || '')) {
        const html = await response.text();
        const id = decodeURIComponent(target.hash.slice(1));
        const escaped = id.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
        if (!new RegExp('id=["\']' + escaped + '["\']').test(html)) failures.push({href,missingFragment:id});
      }
      if (status >= 400 || response.url().includes('/login')) failures.push({href,status});
    }
    fs.writeFileSync(path.join(output,'accessibility-links.json'),JSON.stringify({results,localLinks,externalLinks:[...links].filter(href=>/^https?:\/\//i.test(href)),errors,failures},null,2));
    if (failures.length || errors.length) throw Error(JSON.stringify({failures,errors}));
    console.log(`Browser accessibility passed: ${results.length} page/theme/viewport cases; ${localLinks.length} local links; no WCAG A/AA violations, page overflow or JavaScript errors.`);
  } finally {
    await browser.close();
  }
}
main().catch(error=>{console.error(error.message);process.exitCode=1;});
