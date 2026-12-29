import test from "node:test"
import assert from "node:assert/strict"
import { conversationTitle, formatLike, parseServerTime, priceValue, safeLink, summarize } from "./format.js"

test("titles are never cut in the middle of the first word", () => {
  assert.equal(conversationTitle("wireless headphones"), "wireless headphones")
  assert.equal(conversationTitle("x".repeat(50)), `${"x".repeat(40)}…`)
})

test("a dollar listing stays in dollars", () => {
  assert.equal(priceValue("$1,299.99"), 1299.99)
  assert.equal(formatLike(1299.5, "$1,299.99"), "$1299.50")
})

test("offers are ranked cheapest first, unpriced last", () => {
  const result = summarize([{ price: "$149" }, { price: null }, { price: "$109.90" }])
  assert.deepEqual(result.offers.map((o) => o.price), ["$109.90", "$149", null])
  assert.equal(result.saving, "$39.10")
  assert.equal(result.priced, 2)
  assert.equal(result.highest, "$149")
  assert.deepEqual(result.marks, [0, 100])
})

test("a single price claims no saving and draws no line", () => {
  const result = summarize([{ price: "$20" }, { price: "see site" }])
  assert.equal(result.saving, null)
  assert.deepEqual(result.marks, [])
})

test("offers without any price have no summary of prices", () => {
  assert.equal(summarize([{ price: null }]).priced, 0)
})

test("only web links are clickable", () => {
  assert.equal(safeLink("https://shop.example/a"), "https://shop.example/a")
  assert.equal(safeLink("javascript:alert(1)"), null)
  assert.equal(safeLink(undefined), null)
})

test("server times are read as UTC", () => {
  assert.equal(parseServerTime("2026-12-29 13:20:00").toISOString(), "2026-12-29T13:20:00.000Z")
  assert.equal(parseServerTime("2026-12-29T13:20:00Z").toISOString(), "2026-12-29T13:20:00.000Z")
})
