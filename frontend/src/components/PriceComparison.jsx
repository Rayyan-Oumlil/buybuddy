import { TrendingDown, DollarSign } from "lucide-react"

export const PriceComparison = ({
  bestDeal,
  priceRange,
  totalCompared,
}) => {
  if (!bestDeal || !priceRange) return null

  const savings = priceRange.max - priceRange.min
  const savingsPercent = priceRange.max > 0 ? ((savings / priceRange.max) * 100).toFixed(0) : 0

  // Ensure values are numbers
  const bestPrice = typeof bestDeal.price === "number" ? bestDeal.price : parseFloat(String(bestDeal.price).replace(/[€$,\s]/g, "").replace(",", ".")) || 0
  const minPrice = typeof priceRange.min === "number" ? priceRange.min : parseFloat(String(priceRange.min).replace(/[€$,\s]/g, "").replace(",", ".")) || 0
  const maxPrice = typeof priceRange.max === "number" ? priceRange.max : parseFloat(String(priceRange.max).replace(/[€$,\s]/g, "").replace(",", ".")) || 0

  return (
    <div className="bg-white border border-gray-200 rounded-lg p-4 space-y-3 animate-fade-in shadow-md">
      <div className="flex items-center gap-2">
        <div className="p-2 bg-gray-800 rounded-lg">
          <TrendingDown className="w-5 h-5 text-white" />
        </div>
        <div>
          <h3 className="font-semibold text-sm text-black">Best offer found</h3>
          <p className="text-xs text-gray-600">{totalCompared || 0} products compared</p>
        </div>
      </div>

      <div className="bg-gray-50 rounded-lg p-3 space-y-2">
        <div className="flex items-baseline justify-between">
          <span className="text-sm font-medium text-black line-clamp-2 flex-1">{bestDeal.name || "Product"}</span>
          <span className="text-xs text-gray-500 ml-2">{bestDeal.platform || ""}</span>
        </div>
        <div className="flex items-baseline gap-2">
          <span className="text-2xl font-bold text-black">{bestPrice.toFixed(2)}€</span>
          {savings > 0 && (
            <span className="text-sm text-gray-600 font-medium">
              Save {savingsPercent}%
            </span>
          )}
        </div>
      </div>

      <div className="flex items-center justify-between text-xs pt-2 border-t border-gray-200">
        <div className="flex items-center gap-1 text-gray-600">
          <DollarSign className="w-3 h-3" />
          <span>Price range</span>
        </div>
        <span className="font-medium text-black">
          {minPrice.toFixed(2)}€ - {maxPrice.toFixed(2)}€
        </span>
      </div>
    </div>
  )
}
