import { language, t } from "./text"

const pick = (en, fr) => (language === "fr" ? fr : en)

const example = (label, question, items) => ({
  label,
  question,
  products: items.map(([name, shop, delivery, price, rating, reviews]) => ({
    name,
    price: pick(`$${price.toLocaleString("en-CA", { minimumFractionDigits: 2 })}`, `${price.toLocaleString("fr-CA", { minimumFractionDigits: 2 })} $`),
    amount: price,
    platform: `${t.exampleShop} ${shop}`,
    delivery,
    rating,
    reviews,
  })),
})

// Made up, and labelled as such wherever they are shown.
export const EXAMPLES = {
  headphones: example(pick("Wireless headphones", "Écouteurs sans fil"), pick("wireless headphones under $150", "casque sans fil moins de 150 $"), [
    [pick("Over-ear, noise cancelling, 30 h battery", "Casque à réduction de bruit, 30 h d'autonomie"), "B", pick("Free delivery", "Livraison gratuite"), 109.9, 4.6, 840],
    [pick("Over-ear, foldable, 40 h battery", "Casque pliable, 40 h d'autonomie"), "A", null, 129, 4.7, 2100],
    [pick("Over-ear, premium pads, 35 h battery", "Casque, coussinets de luxe, 35 h d'autonomie"), "C", null, 149, 4.4, 320],
  ]),
  laptop: example(pick("Gaming laptop", "Portable de jeu"), pick("gaming laptop under $1500", "portable de jeu moins de 1500 $"), [
    [pick("15.6-inch, 16 GB, 512 GB", "15,6 po, 16 Go, 512 Go"), "C", pick("Free delivery", "Livraison gratuite"), 1199, 4.3, 190],
    [pick("16-inch, 16 GB, 1 TB", "16 po, 16 Go, 1 To"), "A", null, 1349, 4.6, 510],
    [pick("15.6-inch, 32 GB, 1 TB", "15,6 po, 32 Go, 1 To"), "B", null, 1479, 4.5, 75],
  ]),
  phone: example(pick("Android phone", "Téléphone Android"), pick("Android phone under $600", "téléphone Android moins de 600 $"), [
    [pick("128 GB, 6.1-inch", "128 Go, 6,1 po"), "A", pick("Free delivery", "Livraison gratuite"), 449, 4.5, 1200],
    [pick("256 GB, 6.4-inch", "256 Go, 6,4 po"), "B", null, 529, 4.6, 890],
    [pick("256 GB, 6.7-inch", "256 Go, 6,7 po"), "C", null, 589, 4.4, 430],
  ]),
}
