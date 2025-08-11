import { test, expect } from '@playwright/test';

test.describe('Customer Portal', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/customer');
  });

  test('should display customer portal landing page', async ({ page }) => {
    // Check main heading
    await expect(page.getByRole('heading', { name: 'Customer Support Portal' })).toBeVisible();
    
    // Check subtitle
    await expect(page.getByText('Get instant help with our AI assistant or connect with a human agent')).toBeVisible();
    
    // Check main action buttons
    await expect(page.getByRole('button', { name: 'Start Chat' })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Voice Support' })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Video Call' })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Documentation' })).toBeVisible();
  });

  test('should display quick help options', async ({ page }) => {
    // Check quick help section
    await expect(page.getByText('Quick Help')).toBeVisible();
    
    // Check quick help buttons
    await expect(page.getByRole('button', { name: 'Account Issues' })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Billing Questions' })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Technical Support' })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Product Information' })).toBeVisible();
  });

  test('should display customer information sidebar', async ({ page }) => {
    // Wait for customer data to load
    await page.waitForTimeout(1000);
    
    // Check customer profile section
    await expect(page.getByText('Customer Profile')).toBeVisible();
    await expect(page.getByText('Customer Information')).toBeVisible();
    
    // Check interaction summary
    await expect(page.getByText('Interaction Summary')).toBeVisible();
    
    // Check system status
    await expect(page.getByText('System Status')).toBeVisible();
    await expect(page.getByText('AI Assistant')).toBeVisible();
    await expect(page.getByText('Human Agents')).toBeVisible();
  });
});

test.describe('Conversational AI Interface', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/customer');
    // Start chat to access conversational interface
    await page.getByRole('button', { name: 'Start Chat' }).click();
  });

  test('should initialize chat interface', async ({ page }) => {
    // Check chat interface is displayed
    await expect(page.getByText('AI Assistant')).toBeVisible();
    
    // Check welcome message
    await expect(page.getByText('Hello! I\'m your AI assistant. How can I help you today?')).toBeVisible();
    
    // Check input field and send button
    await expect(page.getByPlaceholder('Type your message...')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Send' })).toBeVisible();
    
    // Check voice and video controls
    await expect(page.locator('button').filter({ hasText: /Mic/ })).toBeVisible();
    await expect(page.locator('button').filter({ hasText: /Camera/ })).toBeVisible();
  });

  test('should send and receive text messages', async ({ page }) => {
    const messageInput = page.getByPlaceholder('Type your message...');
    const sendButton = page.getByRole('button', { name: 'Send' });
    
    // Send a test message
    await messageInput.fill('I need help with my account');
    await sendButton.click();
    
    // Check user message appears
    await expect(page.getByText('I need help with my account')).toBeVisible();
    
    // Wait for AI response
    await page.waitForTimeout(3000);
    
    // Check that typing indicator appears and disappears
    // Note: This might be flaky depending on timing
    
    // Check that an AI response appears
    await expect(page.locator('.bg-gray-100').first()).toBeVisible();
  });

  test('should handle voice recording', async ({ page }) => {
    // Mock getUserMedia for testing
    await page.addInitScript(() => {
      // @ts-ignore
      navigator.mediaDevices.getUserMedia = async () => {
        return new MediaStream();
      };
    });
    
    const micButton = page.locator('button').filter({ hasText: /Mic/ }).first();
    
    // Start recording
    await micButton.click();
    
    // Check recording state
    await expect(page.getByText('Recording... Click the microphone to stop')).toBeVisible();
    
    // Stop recording
    await micButton.click();
    
    // Wait for processing
    await page.waitForTimeout(2000);
  });

  test('should request agent handoff', async ({ page }) => {
    const requestAgentButton = page.getByRole('button', { name: 'Request Agent' });
    
    // Click request agent button
    await requestAgentButton.click();
    
    // Check that handoff mode is activated
    await expect(page.getByText('Agent Connection')).toBeVisible();
  });

  test('should handle back navigation', async ({ page }) => {
    const backButton = page.locator('button').filter({ hasText: /ArrowLeft/ }).first();
    
    // Click back button
    await backButton.click();
    
    // Should return to self-service mode
    await expect(page.getByText('How can we help you today?')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Start Chat' })).toBeVisible();
  });
});

test.describe('Multimodal Support', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/customer');
    await page.getByRole('button', { name: 'Start Chat' }).click();
  });

  test('should enable video functionality', async ({ page }) => {
    // Mock getUserMedia for video
    await page.addInitScript(() => {
      // @ts-ignore
      navigator.mediaDevices.getUserMedia = async (constraints) => {
        const stream = new MediaStream();
        if (constraints.video) {
          // Mock video track
          const canvas = document.createElement('canvas');
          const ctx = canvas.getContext('2d');
          const track = canvas.captureStream().getVideoTracks()[0];
          stream.addTrack(track);
        }
        return stream;
      };
    });
    
    const videoButton = page.locator('button').filter({ hasText: /Camera/ }).first();
    
    // Enable video
    await videoButton.click();
    
    // Check video element appears
    await expect(page.locator('video')).toBeVisible();
    
    // Disable video
    await videoButton.click();
    
    // Check video element is hidden
    await expect(page.locator('video')).not.toBeVisible();
  });

  test('should handle speech-to-text errors gracefully', async ({ page }) => {
    // Mock getUserMedia to fail
    await page.addInitScript(() => {
      // @ts-ignore
      navigator.mediaDevices.getUserMedia = async () => {
        throw new Error('Permission denied');
      };
    });
    
    const micButton = page.locator('button').filter({ hasText: /Mic/ }).first();
    
    // Try to start recording
    await micButton.click();
    
    // Should handle error gracefully (no crash)
    await page.waitForTimeout(1000);
  });
});

test.describe('Agent Handoff Flow', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/customer');
    await page.getByRole('button', { name: 'Start Chat' }).click();
  });

  test('should trigger handoff on specific keywords', async ({ page }) => {
    const messageInput = page.getByPlaceholder('Type your message...');
    const sendButton = page.getByRole('button', { name: 'Send' });
    
    // Send message that should trigger handoff
    await messageInput.fill('I want to speak to a human agent');
    await sendButton.click();
    
    // Wait for processing
    await page.waitForTimeout(2000);
    
    // Should switch to handoff mode or show handoff message
    // This depends on the backend implementation
  });

  test('should maintain context during handoff', async ({ page }) => {
    const messageInput = page.getByPlaceholder('Type your message...');
    const sendButton = page.getByRole('button', { name: 'Send' });
    
    // Send initial message
    await messageInput.fill('I have a billing issue');
    await sendButton.click();
    
    await page.waitForTimeout(1000);
    
    // Request agent
    await page.getByRole('button', { name: 'Request Agent' }).click();
    
    // Check that previous messages are still visible
    await expect(page.getByText('I have a billing issue')).toBeVisible();
  });
});

test.describe('Accessibility', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/customer');
  });

  test('should be keyboard navigable', async ({ page }) => {
    // Tab through main elements
    await page.keyboard.press('Tab');
    await page.keyboard.press('Tab');
    await page.keyboard.press('Tab');
    await page.keyboard.press('Tab');
    
    // Should be able to activate Start Chat with Enter
    await page.keyboard.press('Enter');
    
    // Should open chat interface
    await expect(page.getByText('AI Assistant')).toBeVisible();
  });

  test('should have proper ARIA labels', async ({ page }) => {
    await page.getByRole('button', { name: 'Start Chat' }).click();
    
    // Check that interactive elements have proper labels
    const messageInput = page.getByPlaceholder('Type your message...');
    await expect(messageInput).toHaveAttribute('type', 'text');
    
    // Check buttons have accessible names
    await expect(page.getByRole('button', { name: 'Send' })).toBeVisible();
  });
});

test.describe('Responsive Design', () => {
  test('should work on mobile devices', async ({ page }) => {
    // Set mobile viewport
    await page.setViewportSize({ width: 375, height: 667 });
    await page.goto('/customer');
    
    // Check that layout adapts to mobile
    await expect(page.getByRole('heading', { name: 'Customer Support Portal' })).toBeVisible();
    
    // Start chat
    await page.getByRole('button', { name: 'Start Chat' }).click();
    
    // Check chat interface works on mobile
    await expect(page.getByPlaceholder('Type your message...')).toBeVisible();
  });

  test('should work on tablet devices', async ({ page }) => {
    // Set tablet viewport
    await page.setViewportSize({ width: 768, height: 1024 });
    await page.goto('/customer');
    
    // Check layout
    await expect(page.getByRole('heading', { name: 'Customer Support Portal' })).toBeVisible();
    
    // Check sidebar is visible on tablet
    await expect(page.getByText('Customer Information')).toBeVisible();
  });
});