import { test } from "node:test";
import assert from "node:assert/strict";
import { readInventoryMatch } from "./inventoryMatchForm.ts";

function form() {
  const data = new FormData();
  for (const [name, value] of Object.entries({
    sku: "12345",
    brand: "Example brand",
    model: "Example product",
    page: "https://example.com/product",
    kind: "Tile",
    material: "Ceramic",
    length: "24",
    width: "6",
    thickness: "9.4",
    "store-0": "Example store",
    "name-0": "Example product",
    "vendor-page-0": "https://example.com/product",
  })) data.set(name, value);
  return data;
}

test("converts one format while preserving search dimensions and vendor SKU", () => {
  const data = form();
  data.set("look", "Rustic");
  data.set("texture", "Hand-Scraped");
  data.set("finish", "Matte");
  data.set("edge", "Beveled");
  data.set("price-0", "12.34");
  data.set("discontinued-0", "on");
  data.set("vendor-sku-2", "other");
  data.set("store-2", "Other store");
  data.set("name-2", "Other name");
  data.set("vendor-page-2", "https://example.com/other");
  const match = JSON.parse(JSON.stringify(readInventoryMatch(data, [0, 2])));
  assert.deepEqual(match.formats, [{ shape: "rectangle", size: [61, 15], depth: 9 }]);
  assert.deepEqual([match.length, match.width, match.thickness], [24, 6, 9.4]);
  assert.deepEqual(match.type, {
    kind: "tile", material: "ceramic", look: "rustic",
    texture: "hand-scraped", finish: "matte", edge: "beveled",
  });
  assert.equal(match.vendors[0].sku, "12345");
  assert.equal(match.vendors[0].price, 1234);
  assert.equal(match.vendors[0].discontinued, 1);
  assert.equal(match.vendors[1].sku, "other");
  assert.equal(match.vendors[1].discontinued, 0);
});

test("omits optional depth and rejects dimensions that round to zero", () => {
  const data = form();
  data.delete("thickness");
  const match = JSON.parse(JSON.stringify(readInventoryMatch(data, [0])));
  assert.equal("thickness" in match, false);
  assert.equal("depth" in match.formats[0], false);
  data.set("width", "0.1");
  assert.throws(() => readInventoryMatch(data, [0]), /at least 1 cm/);
});

test("rejects whitespace-only required fields", () => {
  const data = form();
  data.set("sku", "   ");
  assert.throws(() => readInventoryMatch(data, [0]), /SKU is required/);
});

test("converts dollar amounts exactly and rejects excessive precision", () => {
  const data = form();
  for (const [dollars, cents] of [["0.29", 29], ["12", 1200], ["1.5", 150], [".05", 5], ["0", 0]]) {
    data.set("price-0", dollars);
    assert.equal(readInventoryMatch(data, [0]).vendors[0].price, cents);
  }
  data.set("price-0", "1.234");
  assert.throws(() => readInventoryMatch(data, [0]), /at most two decimal places/);
});
