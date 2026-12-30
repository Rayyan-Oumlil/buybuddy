import test from "node:test"
import assert from "node:assert/strict"
import { byRating, cheaperShownBefore, compareWithUsual, formatLike, safeLink, shortNumber, summarize } from "./format.js"
import { RATES, withTax } from "./tax.js"
import { texts } from "./text.js"

test("a price gap is written like the listing", () => {
  assert.equal(formatLike(1299.5, "$1,299.99"), "$1299.50")
  assert.equal(formatLike(39.1, "149,00 €"), "39,10 €")
  assert.equal(formatLike(39.1, "1\u202f299,99 $"), "39,10 $")
})

test("offers are ranked cheapest first", () => {
  const result = summarize([{ price: "$149", amount: 149 }, { price: "$109.90", amount: 109.9 }])
  assert.deepEqual(result.offers.map((o) => o.price), ["$109.90", "$149"])
  assert.equal(result.gap, "$39.10")
  assert.equal(result.highest, "$149")
  assert.deepEqual(result.marks, [0, 100])
})

test("a single price claims no gap and draws no line", () => {
  const result = summarize([{ price: "$20", amount: 20 }])
  assert.equal(result.gap, null)
  assert.deepEqual(result.marks, [])
})

test("thousands of good reviews beat one perfect review, and unrated comes last", () => {
  const names = byRating([{ name: "none" }, { name: "one", rating: 5, reviews: 1 }, { name: "many", rating: 4.8, reviews: 5000 }])
  assert.deepEqual(names.map((o) => o.name), ["many", "one", "none"])
})

test("a dearer answer is not called the best price", () => {
  const messages = [{ products: [{ amount: 60 }] }, { content: "Show me others" }, { products: [{ amount: 108 }] }, { products: [{ amount: 40 }] }]
  assert.deepEqual([0, 2, 3].map((index) => cheaperShownBefore(messages, index)), [false, true, false])
})

test("review counts are short", () => {
  assert.deepEqual([4.6, 87, 1900, 17000].map((n) => shortNumber(n, "en")), ["4.6", "87", "1.9K", "17K"])
  assert.deepEqual([4.6, 1900].map((n) => shortNumber(n, "fr")), ["4,6", "1,9\u00a0k"])
})

test("only web links and our own shop links are clickable", () => {
  assert.equal(safeLink("https://shop.example/a"), "https://shop.example/a")
  assert.equal(safeLink("/api/v1/go/a/1/0"), "/api/v1/go/a/1/0")
  assert.equal(safeLink("javascript:alert(1)"), null)
  assert.equal(safeLink(undefined), null)
})

test("both languages have the same texts", () => {
  assert.deepEqual(Object.keys(texts.fr), Object.keys(texts.en))
  assert.deepEqual(Object.keys(texts.fr.errors), Object.keys(texts.en.errors))
})

test("tax is added in the style of the shop's price", () => {
  assert.equal(withTax({ amount: 100, price: "$100.00" }, "QC"), "$114.98")
  assert.equal(withTax({ amount: 62.99, price: "62,99 $" }, "ON"), "71,18 $")
})

test("every province has a name in both languages", () => {
  for (const { provinces } of Object.values(texts)) assert.deepEqual(Object.keys(provinces).sort(), Object.keys(RATES).sort())
})

test("a price is only called unusual when it clearly is", () => {
  assert.deepEqual([60, 98, 120].map((price) => compareWithUsual(price, 100)), ["low", "same", "high"])
  assert.equal(compareWithUsual(60, null), null)
})
