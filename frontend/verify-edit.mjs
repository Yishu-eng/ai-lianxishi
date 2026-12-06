import { chromium } from 'playwright-core'

const browser = await chromium.launch({
  executablePath: 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
  headless: true
})
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } })
const errors = []
page.on('pageerror', e => errors.push(e.message))

await page.goto('http://127.0.0.1:5173/login', { waitUntil: 'networkidle' })
await page.getByPlaceholder('请输入账号').fill('teacher')
await page.getByPlaceholder('请输入密码').fill('123456')
await page.getByRole('button', { name: /登.*录/ }).click()
await page.waitForURL('**/dashboard')

// 题目管理
await page.getByRole('menuitem', { name: '题目管理' }).click()
await page.waitForTimeout(1000)
// 搜索真题
await page.getByPlaceholder('搜索题干关键词').fill('【真题】')
await page.getByRole('button', { name: '查询' }).click()
await page.waitForTimeout(1000)
console.log('真题列表行数:', await page.locator('.el-table__body tr').count())

// 第一行点编辑
const firstRow = page.locator('.el-table__body tr').first()
const titleBefore = await firstRow.locator('td').nth(1).innerText()
await firstRow.getByRole('button', { name: '编辑' }).click()
await page.waitForTimeout(500)
console.log('编辑弹窗标题:', await page.locator('.el-dialog__title').innerText())
// 改题干（追加后缀）
const textarea = page.locator('.el-dialog textarea').first()
await textarea.fill(titleBefore + '（已编辑验证）')
await page.locator('.el-dialog').getByRole('button', { name: /确.*定/ }).click()
await page.waitForTimeout(1200)
console.log('编辑后第一行题干:', await page.locator('.el-table__body tr').first().locator('td').nth(1).innerText())

// 分类管理编辑
await page.getByRole('menuitem', { name: '知识点分类' }).click()
await page.waitForTimeout(1000)
console.log('分类表格行数:', await page.locator('.el-table__body tr').count())
const catRow = page.locator('.el-table__body tr').first()
await catRow.getByRole('button', { name: '编辑' }).click()
await page.waitForTimeout(400)
console.log('分类编辑弹窗:', await page.locator('.el-dialog__title').innerText())
// 取消即可，不改分类名
await page.locator('.el-dialog').getByRole('button', { name: /取.*消/ }).click()

console.log('页面错误数:', errors.length)
if (errors.length) console.log(errors.slice(0, 3))
await browser.close()
