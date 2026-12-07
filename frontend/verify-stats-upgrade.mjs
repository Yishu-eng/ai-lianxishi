import { chromium } from 'playwright-core'

const browser = await chromium.launch({
  executablePath: 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
  headless: true
})
const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } })
const errors = []
page.on('pageerror', e => errors.push(e.message))

await page.goto('http://127.0.0.1:5173/login', { waitUntil: 'networkidle' })
await page.getByPlaceholder('请输入账号').fill('teacher')
await page.getByPlaceholder('请输入密码').fill('123456')
await page.getByRole('button', { name: /登.*录/ }).click()
await page.waitForURL('**/dashboard')
await page.getByRole('menuitem', { name: '统计分析' }).click()
await page.waitForTimeout(2000)

// 统计页面卡片数（每个 page-card 一个模块）
const cards = await page.locator('.page-card').count()
const canvasCount = await page.locator('canvas').count()
console.log('统计模块卡片数:', cards)
console.log('ECharts canvas 数:', canvasCount)

// 薄弱知识点诊断区
const weakAlert = await page.getByText('共诊断出').count()
const weakItems = await page.locator('.weak-item').count()
console.log('薄弱诊断提示:', weakAlert, '| 薄弱项数:', weakItems)

// 难度/题型图标题
console.log('难度分析图标题:', await page.getByText('难度维度分析').count())
console.log('题型分析图标题:', await page.getByText('题型维度分析').count())

console.log('页面错误数:', errors.length)
if (errors.length) console.log(errors.slice(0, 3))

await page.screenshot({ path: 'D:/projects/ai-lianxishi/evidence/week3/统计页升级验证.png', fullPage: true })
console.log('截图已保存')
await browser.close()
