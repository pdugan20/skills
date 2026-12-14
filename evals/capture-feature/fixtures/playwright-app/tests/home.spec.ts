import { expect, test } from "@playwright/test";

test("adds a note", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("New note").fill("Buy milk");
  await page.getByRole("button", { name: "Add" }).click();
  await expect(page.getByRole("listitem")).toHaveText("Buy milk");
});
