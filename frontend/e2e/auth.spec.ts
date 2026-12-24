import { expect, test } from "@playwright/test"

test.beforeEach(async ({ page }) => {
  // The browser suite is intentionally isolated from real accounts and data.
  await page.route("**/api/auth/refresh", async (route) => {
    await route.fulfill({
      status: 401,
      contentType: "application/json",
      body: JSON.stringify({ detail: "No active session" }),
    })
  })
})

test("shows the sign-in page and links to account creation", async ({ page }) => {
  await page.goto("/login")

  await expect(page).toHaveTitle(/CampusFix/)
  await expect(page.getByRole("heading", { name: "Sign in" })).toBeVisible()
  await expect(page.getByLabel("Email address")).toBeVisible()
  await expect(page.getByLabel("Password", { exact: true })).toBeVisible()
  await expect(page.getByRole("link", { name: /Create a new account/ })).toHaveAttribute(
    "href",
    "/signup",
  )

  await page.getByRole("link", { name: /Create a new account/ }).click()
  await expect(page).toHaveURL(/\/signup$/)
  await expect(page.getByRole("heading", { name: "Create account" })).toBeVisible()
})

test("redirects unauthenticated visitors from protected pages to sign in", async ({ page }) => {
  await page.goto("/profile")

  await expect(page).toHaveURL(/\/login$/)
  await expect(page.getByRole("heading", { name: "Sign in" })).toBeVisible()
})

test("displays a useful message when the login API rejects credentials", async ({ page }) => {
  await page.route("**/api/auth/login", async (route) => {
    await route.fulfill({
      status: 401,
      contentType: "application/json",
      body: JSON.stringify({ detail: "Invalid email or password" }),
    })
  })

  await page.goto("/login")
  await page.getByLabel("Email address").fill("student@example.com")
  await page.getByLabel("Password", { exact: true }).fill("incorrect-password")
  await page.getByRole("button", { name: /Sign in/ }).click()

  await expect(page.getByText("Invalid email or password")).toBeVisible()
  await expect(page).toHaveURL(/\/login$/)
})

test("blocks signup when the password confirmation does not match", async ({ page }) => {
  let signupRequestMade = false
  await page.route("**/api/auth/signup", async (route) => {
    signupRequestMade = true
    await route.fulfill({ status: 500, body: "Unexpected signup request" })
  })

  await page.goto("/signup")
  await page.getByLabel("Full name").fill("CampusFix Test Student")
  await page.getByLabel("Email address").fill("student@example.com")
  await page.getByLabel("Password", { exact: true }).fill("valid-password-123")
  await page.getByLabel("Confirm password").fill("different-password-456")
  await page.getByRole("button", { name: /Create account/ }).click()

  await expect(page.getByText("Passwords do not match.")).toBeVisible()
  expect(signupRequestMade).toBe(false)
  await expect(page).toHaveURL(/\/signup$/)
})
