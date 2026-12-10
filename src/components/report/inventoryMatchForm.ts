import type { InventoryMatch } from "../../lib/api/inventory";

export function readInventoryMatch(data: FormData, vendors: number[]): InventoryMatch {
  const text = (name: string) => String(data.get(name) ?? "").trim();
  const required = (name: string, label: string) => {
    const value = text(name);
    if (!value) throw new Error(`${label} is required.`);
    return value;
  };
  const optionalNumber = (name: string) => {
    const value = text(name);
    if (!value) return undefined;
    const number = Number(value);
    if (!Number.isFinite(number)) throw new Error(`Invalid number for ${name}.`);
    return number;
  };
  const optionalCategory = (name: string) => text(name).toLowerCase() || undefined;
  const priceInCents = (name: string) => {
    const value = text(name);
    if (!value) return undefined;
    if (!/^(?:\d+(?:\.\d{1,2})?|\.\d{1,2})$/.test(value)) {
      throw new Error("Price must be in dollars with at most two decimal places.");
    }
    const [dollars, cents = ""] = value.split(".");
    const price = Number(dollars || "0") * 100 + Number(cents.padEnd(2, "0"));
    if (!Number.isSafeInteger(price)) throw new Error("Price is too large.");
    return price;
  };
  const sku = required("sku", "SKU");
  const length = Number(required("length", "Length"));
  const width = Number(required("width", "Width"));
  const thickness = optionalNumber("thickness");
  const size: [number, number] = [Math.round(length * 2.54), Math.round(width * 2.54)];
  if (!Number.isFinite(length) || !Number.isFinite(width) || size.some((value) => !Number.isSafeInteger(value) || value < 1)) {
    throw new Error("Length and width must each round to at least 1 cm.");
  }
  const depth = thickness === undefined ? undefined : Math.round(thickness);
  if (depth !== undefined && (!Number.isSafeInteger(depth) || (thickness !== undefined && thickness < 0))) {
    throw new Error("Depth must be a non-negative number of millimeters.");
  }

  return {
    sku,
    brand: required("brand", "Brand"),
    model: required("model", "Model"),
    page: required("page", "Product page"),
    series: text("series") || undefined,
    type: {
      kind: required("kind", "Type").toLowerCase(),
      material: required("material", "Material").toLowerCase(),
      look: optionalCategory("look"),
      texture: optionalCategory("texture"),
      finish: optionalCategory("finish"),
      edge: optionalCategory("edge"),
    },
    formats: [{ shape: "rectangle", size, depth }],
    length,
    width,
    thickness,
    vendors: vendors.map((id, index) => ({
      sku: index === 0 ? sku : required(`vendor-sku-${id}`, "Vendor SKU"),
      store: required(`store-${id}`, "Vendor store"),
      name: required(`name-${id}`, "Vendor name"),
      page: required(`vendor-page-${id}`, "Vendor page"),
      price: priceInCents(`price-${id}`),
      discontinued: data.has(`discontinued-${id}`) ? 1 : 0,
    })),
  };
}
