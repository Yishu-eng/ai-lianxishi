import { chromium } from 'playwright-core'

const browser = await chromium.launch({
  executablePath: 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
  headless: true
})
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } })
const errors = []
page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()) })
page.on('pageerror', err => errors.push('PAGEERROR: ' + err.message))

await page.goto('http://127.0.0.1:5173/login', { waitUntil: 'networkidle' })
console.log('1. 登录页标题:', await page.title())
console.log('   登录按钮数:', await page.getByRole('button', { name: /登.*录/ }).count())

// 登录老师
await page.getByPlaceholder('请输入账号').fill('teacher')
await page.getByPlaceholder('请输入密码').fill('123456')
await page.getByRole('button', { name: /登.*录/ }).click()
await page.waitForURL('**/dashboard', { timeout: 10000 })
await page.waitForTimeout(1500)
console.log('2. 登录后URL:', page.url())
console.log('   侧边菜单:', (await page.locator('.el-menu-item').allTextContents()).join(' | '))

// 进统计分析页
await page.getByText('统计分析', { exact: true }).first().click()
await page.waitForTimeout(2000)
console.log('3. 统计页URL:', page.url())
console.log('   图表canvas数:', await page.locator('canvas').count())
console.log('   热门题目行数:', await page.locator('.el-table__body tr').count())
await page.screenshot({ path: 'D:/projects/ai-lianxishi/frontend/verify-student-teacher.png', fullPage: true })

// 排行榜页
await page.getByText('考试排行榜', { exact: true }).first().click()
await page.waitForTimeout(1500)
console.log('4. 排行榜URL:', page.url())
console.log('   榜单行数:', await page.locator('.rank-row').count())

console.log('5. 页面错误数:', errors.length)
errors.slice(0, 10).forEach(e => console.log('   ERR:', e.slice(0, 200)))

await browser.close()
