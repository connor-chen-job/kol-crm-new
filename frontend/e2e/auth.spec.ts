import { test, expect } from '@playwright/test'

test.describe('Authentication', () => {
  test('login page loads', async ({ page }) => {
    await page.goto('/login')
    await expect(page.locator('form')).toBeVisible()
  })

  test('login with valid credentials redirects to dashboard', async ({ page }) => {
    await page.goto('/login')
    await page.fill('input[type="text"], input[placeholder*="邮箱"]', 'admin@kol-crm.com')
    await page.fill('input[type="password"]', 'admin123456')
    await page.click('button[type="submit"], button:has-text("登录")')

    await expect(page).toHaveURL(/dashboard/, { timeout: 10_000 })
  })

  test('login with wrong password shows error', async ({ page }) => {
    await page.goto('/login')
    await page.fill('input[type="text"], input[placeholder*="邮箱"]', 'admin@kol-crm.com')
    await page.fill('input[type="password"]', 'wrongpassword')
    await page.click('button[type="submit"], button:has-text("登录")')

    await expect(page.locator('.el-message--error, .el-message')).toBeVisible({ timeout: 5_000 })
  })

  test('unauthenticated user is redirected to login', async ({ page }) => {
    await page.goto('/dashboard')
    await expect(page).toHaveURL(/login/)
  })
})
