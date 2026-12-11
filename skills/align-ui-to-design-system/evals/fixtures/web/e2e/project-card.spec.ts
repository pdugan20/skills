import { expect, test } from '@playwright/test';

for (const width of [375, 768, 1280]) {
  test('project card at ' + width + 'px', async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    await page.goto('/dev/projects');
    await page.keyboard.press('Tab');
    await expect(page.getByRole('link', { name: 'Tide tables' })).toBeFocused();
  });
}
