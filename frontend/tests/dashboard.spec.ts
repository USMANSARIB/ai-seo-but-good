import { test, expect } from '@playwright/test';

test.describe('ModelScope AI Integration', () => {

    test('Landing Page loads and shows Backend Online', async ({ page }) => {
        // 1. Go to landing page
        await page.goto('http://127.0.0.1:3000');

        // 2. Check title
        await expect(page).toHaveTitle(/ModelScope AI/);

        // 3. Check System Status
        const statusLocator = page.locator('span.font-mono.text-xs >> text=BACKEND:').first();
        // Wait for it to become ONLINE
        await expect(statusLocator).toContainText('ONLINE', { timeout: 10000 });

        // 4. Verify "Dark Mode"
        const html = page.locator('html');
        await expect(html).toHaveClass(/dark/);
    });

    test('Dashboard loads and renders Charts', async ({ page }) => {
        // 1. Navigate to Dashboard
        await page.goto('http://127.0.0.1:3000/dashboard');

        // 2. Wait for loading to disappear
        await expect(page.locator('text=LOADING')).not.toBeVisible();

        // 3. Verify Header
        await expect(page.locator('h1')).toContainText('ModelScope AI / Dashboard');

        // 4. Verify Data from Seed (GPT-4 42%)
        // Use .first() to avoid conflict between Card and Chart
        await expect(page.locator('text=GPT-4').first()).toBeVisible();
        await expect(page.locator('text=42%').first()).toBeVisible();

        // 5. Verify Competitor Table
        await expect(page.locator('text=HubSpot')).toBeVisible();
        await expect(page.locator('text=Salesforce')).toBeVisible();
    });

});
