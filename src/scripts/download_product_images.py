from services.image_service import ImageService

CATEGORIES = {
    "Electronics": [
        "Smartphones",
        "Laptops",
        "Headphones",
        "Smart Watches",
        "Cameras"
    ],

    "Fashion": [
        "T-Shirts",
        "Jeans",
        "Shoes",
        "Dresses",
        "Jackets"
    ],

    "Home": [
        "Furniture",
        "Kitchen",
        "Home Decor",
        "Storage",
        "Bedding"
    ],

    "Beauty": [
        "Skincare",
        "Haircare",
        "Makeup",
        "Perfume",
        "Wellness"
    ],

    "Sports": [
        "Fitness Equipment",
        "Outdoor Sports",
        "Cycling",
        "Running",
        "Yoga"
    ],

    "Grocery": [
        "Snacks",
        "Beverages",
        "Breakfast",
        "Pantry",
        "Organic Food"
    ],

    "Books": [
        "Fiction",
        "Business",
        "Technology",
        "Self Help",
        "Children"
    ],

    "Toys": [
        "Educational Toys",
        "Action Figures",
        "Board Games",
        "Puzzles",
        "STEM Toys"
    ]
}


service = ImageService()

for category, subcategories in CATEGORIES.items():

    for subcategory in subcategories:

        print(f"\nDownloading {subcategory}...")

        service.download_subcategory(
            category=category,
            subcategory=subcategory,
            count=10,
        )

print("\nFinished downloading images.")