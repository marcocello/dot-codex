import { expect, test } from '@playwright/test'

test('adds and packs an item without a backend', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByRole('heading', { name: 'Packing list' })).toBeVisible()
  await page.getByRole('textbox', { name: 'Item name' }).fill('Trail map')
  await page.getByRole('button', { name: 'Add item' }).click()
  await page.getByRole('checkbox', { name: 'Trail map' }).check()
  await expect(page.getByRole('status')).toHaveText('1 of 2 packed')
  await expect(page.getByRole('textbox', { name: 'Item name' })).toHaveValue('')
})
