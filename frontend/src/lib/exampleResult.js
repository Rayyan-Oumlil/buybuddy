const example = (label, question, items) => ({
  label,
  question,
  products: items.map(([name, shop, note, price]) => ({
    name,
    price,
    platform: `Example shop ${shop}`,
    description: note,
  })),
})

// Made up, and labelled as such wherever they are shown.
export const EXAMPLES = {
  headphones: example("Wireless headphones", "wireless headphones under $150", [
    ["Over-ear, noise cancelling", "B", "30 h battery", "$109.90"],
    ["Over-ear, foldable", "A", "40 h battery", "$129.00"],
    ["Over-ear, premium pads", "C", "35 h battery", "$149.00"],
  ]),
  laptop: example("Gaming laptop", "gaming laptop under $1500", [
    ["15.6-inch, 16 GB, 512 GB", "C", "Ships in 2 days", "$1,199.00"],
    ["16-inch, 16 GB, 1 TB", "A", "Ships in 4 days", "$1,349.00"],
    ["15.6-inch, 32 GB, 1 TB", "B", "Ships in 3 days", "$1,479.00"],
  ]),
  phone: example("Android phone", "Android phone under $600", [
    ["128 GB, 6.1-inch", "A", "New", "$449.00"],
    ["256 GB, 6.4-inch", "B", "New", "$529.00"],
    ["256 GB, 6.7-inch", "C", "New", "$589.00"],
  ]),
}
