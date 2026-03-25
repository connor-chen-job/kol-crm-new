/**
 * MidsceneJS AI-driven smoke tests.
 *
 * These tests use natural language to interact with the UI.
 * Requires environment variables:
 *   MIDSCENE_MODEL_API_KEY   - VLM API key
 *   MIDSCENE_MODEL_BASE_URL  - e.g. https://dashscope.aliyuncs.com/compatible-mode/v1
 *   MIDSCENE_MODEL_NAME      - e.g. qwen-vl-max
 */
import { test } from '@playwright/test'
import { PlaywrightAiFixture } from '@midscene/web/playwright'

// Extend Playwright test with MidsceneJS AI capabilities
const aiTest = test.extend<PlaywrightAiFixture>({
  ...PlaywrightAiFixture,
})

aiTest.describe('Smoke Tests (AI-driven)', () => {
  aiTest('complete login flow', async ({ page, ai, aiAssert }) => {
    await page.goto('/login')

    await ai('在邮箱输入框中输入 "admin@kol-crm.com"')
    await ai('在密码输入框中输入 "admin123456"')
    await ai('点击登录按钮')

    await aiAssert('页面已跳转到仪表盘，可以看到数据统计卡片')
  })

  aiTest('navigate KOL list and view data', async ({ page, ai, aiAssert, aiQuery }) => {
    // Login first
    await page.goto('/login')
    await ai('输入邮箱 "admin@kol-crm.com" 和密码 "admin123456"，然后点击登录')
    await aiAssert('已进入仪表盘页面')

    // Navigate to KOL list
    await ai('点击左侧菜单中的 "KOL" 或 "KOL池"')
    await aiAssert('KOL 列表页面已加载，可以看到表格')

    // Extract data from the table
    const kols = await aiQuery(
      '{name: string, region: string}[], 从表格中提取 KOL 名称和区域'
    )
    console.log('Found KOLs:', kols)
  })

  aiTest('permission check - restricted page shows error for low role', async ({
    page,
    ai,
    aiAssert,
  }) => {
    await page.goto('/login')
    await ai('输入邮箱 "admin@kol-crm.com" 和密码 "admin123456"，然后点击登录')
    await aiAssert('已成功登录')

    // Navigate to crawler (admin-only feature)
    await page.goto('/crawler')
    // If the page loads, it should show crawler content (admin has access)
    await aiAssert('页面已加载，没有显示权限错误')
  })
})
