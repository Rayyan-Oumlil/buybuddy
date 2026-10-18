import { ExternalLink, ShoppingCart } from "lucide-react"
import { Button } from "@/components/ui/button"

export const ProductCard = ({
  name,
  price,
  link,
  platform,
  image,
  description,
}) => {
  // Format price - handle both number and string
  const priceValue = typeof price === "number" ? price : parseFloat(String(price).replace(/[€$,\s]/g, "").replace(",", ".")) || 0
  const formattedPrice = isNaN(priceValue) ? "N/A" : `${priceValue.toFixed(2)}€`

  return (
    <div className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-200 overflow-hidden border border-gray-200">
      {image && (
        <div className="aspect-square bg-gray-100 relative overflow-hidden">
          <img
            src={image}
            alt={name}
            className="w-full h-full object-cover"
            onError={(e) => {
              e.target.style.display = "none"
            }}
          />
        </div>
      )}
      <div className="p-4 space-y-2">
        <div className="flex items-start justify-between gap-2">
          <h3 className="font-semibold text-sm text-black line-clamp-2 flex-1">{name}</h3>
          <span className="text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded whitespace-nowrap">{platform}</span>
        </div>
        {description && (
          <p className="text-xs text-gray-600 line-clamp-2">{description}</p>
        )}
        <div className="flex items-center justify-between gap-2 pt-2">
          <div className="text-xl font-bold text-black">
            {formattedPrice}
          </div>
          <Button
            size="sm"
            asChild
            variant="outline"
            className="text-xs"
          >
            <a href={link} target="_blank" rel="noopener noreferrer">
              View
              <ExternalLink className="w-3 h-3 ml-1" />
            </a>
          </Button>
        </div>
      </div>
    </div>
  )
}
