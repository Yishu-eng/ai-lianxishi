import { chromium } from 'playwright-core'

const browser = await chromium.launch({
  executablePath: 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
  headless: true
})
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } })
const errors = []
page.on('pageerror', err => errors.push(err.message))

await page.goto('http://127.0.0.1:5173/login', { waitUntil: 'networkidle' })
await page.getByPlaceholder('请输入账号').fill('student')
await page.getByPlaceholder('请输入密码').fill('123456')
await page.getByRole('button', { name: /登.*录/ }).click()
await page.waitForURL('**/dashboard', { timeout: 10000 })
await page.waitForTimeout(1200)
const menus = await page.locator('.el-menu-item').allTextContents()
console.log('学生端菜单:', menus.join(' | '))
console.log('是否误见题目管理:', menus.some(m => m.includes('题目管理')))

// 刷题页
await page.getByRole('menuitem', { name: '在线刷题' }).click()
await page.waitForTimeout(1500)
console.log('刷题页题目卡片:', await page.locator('.question-card').count())

// 错题本
await page.getByRole('menuitem', { name: '错题本' }).click()
await page.waitForTimeout(1500)
console.log('错题本掌握度表格行:', await page.locator('.el-table__body tr').count())

// 尝试直接访问老师专属路由，应被踢回 dashboard
await page.goto('http://127.0.0.1:5173/questions', { waitUntil: 'networkidle' })
await page.waitForTimeout(1000)
console.log('学生强访题目管理后URL:', page.url())

console.log('页面错误数:', errors.length)
await browser.close()
