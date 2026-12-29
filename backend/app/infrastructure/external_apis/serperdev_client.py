import requests
from typing import List, Dict, Optional
from app.core.config import settings
from app.models.schemas import Product


class SerperDevClient:
    """Client for SerperDev API to search products."""
    
    # Mapping of country names to ISO country codes for SerperDev API
    COUNTRY_CODES = {
        "canada": "ca",
        "france": "fr",
        "usa": "us",
        "united states": "us",
        "uk": "gb",
        "united kingdom": "gb",
        "australia": "au",
        "germany": "de",
        "spain": "es",
        "italy": "it",
        "japan": "jp",
        "china": "cn",
        "india": "in",
        "brazil": "br",
        "mexico": "mx",
    }
    
    # Google Shopping in the US lists nothing for brands not sold there (e.g. Huawei).
    DEFAULT_COUNTRY = "ca"

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.serper_api_key
        self.shopping_url = "https://google.serper.dev/shopping"
    
    def _get_country_code(self, location: Optional[str] = None) -> str:
        """
        Convert location name to ISO country code for SerperDev API.
        
        Args:
            location: Country name in lowercase (e.g., "canada", "france")
            
        Returns:
            ISO country code (e.g., "ca", "fr") or "ca" as default
        """
        if not location:
            return self.DEFAULT_COUNTRY
        
        location_lower = location.lower().strip()
        
        # Direct match
        if location_lower in self.COUNTRY_CODES:
            return self.COUNTRY_CODES[location_lower]
        
        # Check if location contains a country name
        for country, code in self.COUNTRY_CODES.items():
            if country in location_lower or location_lower in country:
                return code
        
        return self.DEFAULT_COUNTRY
    
    def search_products(self, query: str, num_results: int = 10, location: Optional[str] = None) -> List[Product]:
        """
        Search products using SerperDev API.
        
        Args:
            query: Search query (e.g., "laptop gaming under 1500 dollars")
            num_results: Number of results to return (default: 10)
            location: Country or region (e.g., "canada", "france") - will set gl parameter
            
        Returns:
            List of Product objects
        """
        if not self.api_key or self.api_key == "":
            raise ValueError("SerperDev API key is required. Set SERPER_API_KEY in .env")
        
        headers = {
            "X-API-KEY": self.api_key,
            "Content-Type": "application/json"
        }
        
        # Get country code for geographic targeting
        country_code = self._get_country_code(location)
        
        # Shopping results only: web pages have no price or picture and are not offers.
        response = requests.post(
            self.shopping_url,
            json={"q": query, "num": num_results, "gl": country_code, "hl": "en"},
            headers=headers,
            timeout=10
        )
        response.raise_for_status()

        return [
            Product(
                name=item.get("title", ""),
                price=item.get("price", ""),
                description=item.get("snippet", ""),
                link=item.get("link", ""),
                platform=item.get("source") or self._extract_platform(item.get("link", "")),
                image=item.get("imageUrl")
            )
            for item in response.json().get("shopping", [])[:num_results]
        ]
    
    def _extract_platform(self, url: str) -> str:
        """Extract platform name from URL."""
        if not url:
            return "Unknown"
        
        url_lower = url.lower()
        
        if "amazon" in url_lower:
            return "Amazon"
        elif "ebay" in url_lower:
            return "eBay"
        elif "walmart" in url_lower:
            return "Walmart"
        elif "bestbuy" in url_lower:
            return "Best Buy"
        elif "target" in url_lower:
            return "Target"
        elif "newegg" in url_lower:
            return "Newegg"
        else:
            # Extract domain name
            try:
                from urllib.parse import urlparse
                domain = urlparse(url).netloc
                # Remove www. and get main domain
                domain = domain.replace("www.", "").split(".")[0]
                return domain.capitalize()
            except:
                return "Unknown"

