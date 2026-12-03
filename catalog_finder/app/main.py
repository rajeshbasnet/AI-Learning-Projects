from catalog_finder.app.scripts.os_startup_action import bulk_index_catalog_products
from catalog_finder.app.compare import perform_keyword_search, perform_meaning_search
from catalog_finder.app.models.product import Product, ProductResultWithScore

bulk_index_catalog_products()

answer = input("Do you want to perform search now ?. [Y/N] \n")

if answer == "Y":
    queries = ["TP-24", "bag that opens like a suitcase", "gluten-free pasta"]

    for index, query in enumerate(queries, start=1):
        print(f"\nQuery [{index}/{len(queries)}]: {query}")
        keyword_search_result = perform_keyword_search(query)
        meaning_search_result = perform_meaning_search(query)

        print("Keyword Search Results:")
        for idx, source in enumerate(keyword_search_result, start=1):
            product: ProductResultWithScore = ProductResultWithScore(**source["_source"])
            product.score = source["_score"]
            print(f"  Rank: {idx}. SKU: {product.sku} Name: {product.name} Score: {product.score}")

        print("\n")

        print("Meaning Search Results:")
        for idx, source in enumerate(meaning_search_result, start=1):
            product: ProductResultWithScore = ProductResultWithScore(**source["_source"])
            product.score = source["_score"]
            print(
                f"  Rank: {idx}. SKU: {product.sku} Name: {product.name}. Opening: {product.specs.opening} Score: {product.score}")

else:
    SystemExit(0)