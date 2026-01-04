import { test, expect, request } from '@playwright/test';

// Configuration
const FRONTEND_URL = 'http://localhost:3000';
const BACKEND_URL = 'http://127.0.0.1:8000';

test.describe('QA Audit: System Verification', () => {

  // --- 2. Integration Tests (API) ---
  
  test('IT-A-01: Backend Health Check', async ({ request }) => {
    const response = await request.get(`${BACKEND_URL}/health`);
    expect(response.ok()).toBeTruthy();
    const json = await response.json();
    expect(json).toHaveProperty('status', 'healthy');
  });

  test('IT-A-04: Get Recent Scans API', async ({ request }) => {
    const response = await request.get(`${BACKEND_URL}/scans/recent`);
    expect(response.ok()).toBeTruthy();
    const json = await response.json();
    expect(json).toHaveProperty('scans');
    expect(Array.isArray(json.scans)).toBeTruthy();
  });

  // --- 4. Frontend Component Tests (Dashboard & Overlay) ---

  test('FE-D-01: Dashboard Loads', async ({ page }) => {
    await page.goto(`${FRONTEND_URL}/dashboard`);
    // Check for title or main heading
    await expect(page.getByText('ModelScope AI / Dashboard')).toBeVisible();
    // Check for "Overview" tab active by default
    await expect(page.getByRole('button', { name: 'Overview' })).toBeVisible();
  });

  test('FE-O-01: Overlay View - Disclaimer Presence', async ({ page }) => {
    // Navigate to Analysis page
    await page.goto(`${FRONTEND_URL}/analysis`);
    
    // We expect the disclaimer to be visible IF a scan is selected.
    // However, if no scans exist, it shows "No scans found".
    // We need to ensure at least one scan exists or handle empty state.
    
    // Check if "Recent Scans" sidebar exists
    await expect(page.getByText('Recent Scans')).toBeVisible();
    
    // If scans list is not empty, click the first one
    const scanButton = page.locator('button').filter({ hasText: 'ID:' }).first();
    
    if (await scanButton.count() > 0) {
        await scanButton.click();
        
        // Check for Model buttons (nested results)
        // If the Refinement was applied, we have sub-buttons for models
        // We need to click a model result button.
        // The refined code has buttons with model names inside the scan div.
        
        // Wait for results to expand/be visible
        // We'll look for the first button inside the list that is likely a result
        // Or check if the overlay view is loaded.
        
        // Wait for Overlay View to load (or "Select a completed scan" placeholder to disappear)
        // Assuming we clicked a model result or the page auto-selected one.
        // The page logic "Auto-select first result of first scan" should trigger.
        
        // Check for the Disclaimer
        // "Explanatory Only"
        await expect(page.getByText('Explanatory Only')).toBeVisible({ timeout: 10000 });
        
        // FE-O-03: Engine Data Rendering
        // Check for "Information Gain Detector"
        await expect(page.getByText('Information Gain Detector')).toBeVisible();
        
    } else {
        console.log('Skipping FE-O-01 details as no scans found.');
    }
  });

  test('FE-O-03: Tab Switching', async ({ page }) => {
    await page.goto(`${FRONTEND_URL}/dashboard`);
    await page.getByRole('button', { name: 'Why We Lose' }).click();
    await expect(page.getByText('Why Competitors Are Winning')).toBeVisible();
  });

  // --- 5. Security & Safety Tests ---

  test('SEC-03: Forbidden Terminology Check', async ({ page }) => {
    await page.goto(`${FRONTEND_URL}/analysis`);
    
    const bodyText = await page.locator('body').innerText();
    
    expect(bodyText).not.toContain('Guaranteed Ranking');
    expect(bodyText).not.toContain('Caused by');
    expect(bodyText).not.toContain('Model prefers because');
  });

});
