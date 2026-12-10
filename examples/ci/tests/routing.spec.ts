import { test, expect } from "@playwright/test";

test("shipping-form", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Topic").selectOption("shipping");
  await page.getByRole("button", { name: "Find support" }).press("Enter");
  await expect(page.getByRole("status")).toHaveText("Shipping status article");
});

test("billing-form", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Topic").selectOption("billing");
  await page.getByRole("button", { name: "Find support" }).press("Enter");
  await expect(page.getByRole("status")).toHaveText("Billing specialist");
});
