import { test, expect } from '@playwright/test'

// Shared login helper
async function login(page: import('@playwright/test').Page) {
  await page.goto('/login')
  await page.fill('input[type="text"], input[placeholder*="邮箱"]', 'admin@kol-crm.com')
  await page.fill('input[type="password"]', 'admin123456')
  await page.click('button[type="submit"], button:has-text("登录")')
  await expect(page).toHaveURL(/dashboard/, { timeout: 10_000 })
}

test.describe('KOL Management', () => {
  test.beforeEach(async ({ page }) => {
    await login(page)
  })

  test('KOL list page loads', async ({ page }) => {
    await page.goto('/kols')
    await expect(page).toHaveURL(/kols/)
    // Table or list should be visible
    await expect(page.locator('table, .el-table')).toBeVisible({ timeout: 10_000 })
  })

  test('navigate to create KOL form', async ({ page }) => {
    await page.goto('/kols')
    // Look for a create/add button
    const addBtn = page.locator('button:has-text("新增"), button:has-text("添加"), a:has-text("新增")')
    if (await addBtn.isVisible()) {
      await addBtn.click()
      await expect(page).toHaveURL(/kols\/new/)
    }
  })
})
