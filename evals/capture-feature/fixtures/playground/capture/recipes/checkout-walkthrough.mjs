import { expect } from "@playwright/test";

export const checkoutWalkthrough = {
  route: "/checkout?seed=demo",
  viewport: { width: 1280, height: 800 },
  async run(page, { baseURL, checkpoint }) {
    await page.goto(baseURL + this.route);
    await expect(page.getByRole("heading", { name: "Checkout" })).toBeVisible();
    await checkpoint("01-cart");
    await page.getByRole("button", { name: "Continue to payment" }).click();
    await expect(page.getByRole("heading", { name: "Payment" })).toBeVisible();
    await checkpoint("02-payment");
    await page.getByRole("button", { name: "Pay now" }).click();
    await expect(page.getByText("Order confirmed")).toBeVisible();
    await page.waitForTimeout(800); // Presentation pause on the result.
    await checkpoint("03-confirmed");
  },
  message: (url) => "Checkout walkthrough, re-recorded on the current build. Prototype: " + url + "\nQuestion: is the payment step clear enough to finish without help?",
};
