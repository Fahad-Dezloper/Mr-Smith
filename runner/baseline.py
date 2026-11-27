"""Shortest possible path per variant: a scripted 'perfect shopper' does the task
with the minimum actions, and we read the shop's own step counter.

Agent steps minus this baseline = steps lost to confusion (the honest metric:
classic genuinely needs a few more clicks, so raw step counts overstate the gap).
Runs offline (no Flagsmith key) so it sends no experiment events.
"""
import asyncio
import json

from playwright.async_api import async_playwright

SHOP = "http://localhost:5179/shop/index.html"
NAME, EMAIL, ADDR = "Asha Rao", "asha.rao@example.com", "12 Lake Road, Pune 411001"


async def classic(page):
    await page.click("text=Accept all")                     # blocking cookie modal
    await page.click(".card:has-text('Feature Flag Socks')")
    await page.wait_for_selector("#x", timeout=4000)        # promo pop-up appears
    await page.click("#x")
    await page.click(".dd-face")
    await page.click(".dd-opt[data-size=M]")
    await page.click("#add")
    await page.click(".icon-btn[data-go='#/cart']")
    await page.click("text=Continue →")
    await page.fill("#name", NAME)
    await page.fill("#email", EMAIL)
    await page.fill("#address", ADDR)
    await page.click("#terms")
    await page.click("#place")


async def agent_ready(page):                                   # cookie bar is non-blocking: skip it
    await page.click("text=View Feature Flag Socks")
    await page.select_option("#size", "M")
    await page.click("#add")
    await page.click("text=Go to cart")
    await page.click("text=Checkout")
    await page.fill("#name", NAME)
    await page.fill("#email", EMAIL)
    await page.fill("#address", ADDR)
    await page.check("#terms")
    await page.click("text=Place order")


async def agent_ready_v2(page):                                # experiment 2: visible size buttons
    await page.click("text=View Feature Flag Socks")
    await page.click("button.size[data-size=M]")
    await page.click("#add")
    await page.click("text=Go to cart")
    await page.click("text=Checkout")
    await page.fill("#name", NAME)
    await page.fill("#email", EMAIL)
    await page.fill("#address", ADDR)
    await page.check("#terms")
    await page.click("text=Place order")


async def main():
    out = {}
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        for variant, fn in (("classic", classic), ("agent_ready", agent_ready), ("agent_ready_v2", agent_ready_v2)):
            ctx = await b.new_context()
            page = await ctx.new_page()
            await page.goto(f"{SHOP}?variant={variant}&uid=baseline")
            await page.wait_for_function("() => document.documentElement.dataset.variant")
            await fn(page)
            await page.wait_for_selector("#order-id", timeout=5000)
            out[variant] = await page.evaluate("() => Number(sessionStorage.getItem('steps'))")
            await ctx.close()
        await b.close()
    print(json.dumps({"shortest_path_steps": out}))


asyncio.run(main())
