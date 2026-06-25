# CommerceMind AI Recommendation Architecture

## Recommendation Sections

CommerceMind AI exposes nine modular recommendation sections. Each section is backed by its own service so algorithms can evolve independently without changing the storefront API contract.

| Section | Service | Algorithms |
| --- | --- | --- |
| Personalized For You | `PersonalizedRecommendationService` | Hybrid recommendation engine, collaborative filtering, content-based filtering, popularity score, user behaviour score |
| Similar Products | `SimilarProductsService` | Content-based filtering, TF-IDF, cosine similarity |
| Frequently Bought Together | `FrequentlyBoughtTogetherService` | Apriori, association rules |
| Customers Also Bought | `CustomersAlsoBoughtService` | Collaborative filtering, SVD |
| Trending In Your Category | `TrendingCategoryService` | Popularity-based recommendation |
| Reorder Suggestions | `ReorderSuggestionsService` | Rule-based recommendation |
| Cart Recovery Suggestions | `CartRecoveryService` | Collaborative filtering, content similarity, business rules |
| Upsell Recommendations | `UpsellRecommendationService` | Business rules, content similarity |
| Cross-Sell Recommendations | `CrossSellRecommendationService` | Apriori, association rules |

## Architecture Diagram

```mermaid
flowchart TD
    Client[Web / Mobile Storefront]
    API[Recommendation API Gateway]
    Orchestrator[Recommendation Orchestrator]

    Client --> API
    API --> Orchestrator

    Orchestrator --> Personalized[PersonalizedRecommendationService]
    Orchestrator --> Similar[SimilarProductsService]
    Orchestrator --> FBT[FrequentlyBoughtTogetherService]
    Orchestrator --> AlsoBought[CustomersAlsoBoughtService]
    Orchestrator --> Trending[TrendingCategoryService]
    Orchestrator --> Reorder[ReorderSuggestionsService]
    Orchestrator --> CartRecovery[CartRecoveryService]
    Orchestrator --> Upsell[UpsellRecommendationService]
    Orchestrator --> CrossSell[CrossSellRecommendationService]

    Personalized --> Hybrid[Hybrid Engine]
    Hybrid --> Collaborative[Collaborative Filtering]
    Hybrid --> ContentBased[Content-Based Filtering]
    Hybrid --> Popularity[Popularity Score]
    Hybrid --> Behaviour[User Behaviour Score]

    Similar --> TFIDF[TF-IDF Vectorizer]
    Similar --> Cosine[Cosine Similarity]

    FBT --> AprioriA[Apriori]
    FBT --> AssocA[Association Rules]

    AlsoBought --> CF[Collaborative Filtering]
    AlsoBought --> SVD[SVD]

    Trending --> PopularityBased[Popularity-Based Ranking]
    Reorder --> Rules[Rule-Based Engine]

    CartRecovery --> CartCF[Collaborative Filtering]
    CartRecovery --> CartSimilarity[Content Similarity]
    CartRecovery --> CartRules[Business Rules]

    Upsell --> UpsellRules[Business Rules]
    Upsell --> UpsellSimilarity[Content Similarity]

    CrossSell --> AprioriB[Apriori]
    CrossSell --> AssocB[Association Rules]

    ProductDB[(Product Catalog DB)]
    UserDB[(User Profile DB)]
    OrderDB[(Orders DB)]
    EventStore[(User Events Store)]
    FeatureStore[(Feature Store)]
    ModelRegistry[(Model Registry)]
    Cache[(Recommendation Cache)]

    Personalized --> FeatureStore
    Similar --> ProductDB
    FBT --> OrderDB
    AlsoBought --> OrderDB
    Trending --> EventStore
    Reorder --> OrderDB
    CartRecovery --> EventStore
    Upsell --> ProductDB
    CrossSell --> OrderDB

    Collaborative --> ModelRegistry
    SVD --> ModelRegistry
    ContentBased --> FeatureStore

    Orchestrator --> Cache
    Cache --> API
```

## Service Responsibilities

### `PersonalizedRecommendationService`

Builds the primary homepage or account-level recommendation feed. It combines collaborative signals, product attributes, global popularity, and user behaviour events into a hybrid ranking score.

Primary inputs:
- User profile
- Browsing history
- Purchase history
- Product metadata
- Popularity metrics

Primary output:
- Ranked personalized product list

### `SimilarProductsService`

Returns products that are semantically or categorically close to a selected product. Product text, tags, category, brand, and attributes are transformed into vectors using TF-IDF, then ranked using cosine similarity.

Primary inputs:
- Current product ID
- Product metadata
- Product description vectors

Primary output:
- Similar product list

### `FrequentlyBoughtTogetherService`

Finds products frequently purchased in the same transaction. It uses Apriori and association rules over historical orders.

Primary inputs:
- Current product ID or cart items
- Historical order baskets

Primary output:
- Bundled product recommendations

### `CustomersAlsoBoughtService`

Recommends products bought by customers with similar purchase patterns. SVD is used to learn latent relationships between users and products.

Primary inputs:
- User ID
- User-product interaction matrix
- Purchase history

Primary output:
- Collaborative product recommendations

### `TrendingCategoryService`

Ranks products by recent popularity inside the active category. It can use views, purchases, add-to-cart events, and conversion velocity.

Primary inputs:
- Category ID
- Recent user events
- Sales velocity

Primary output:
- Trending category products

### `ReorderSuggestionsService`

Suggests products that the user may need to buy again. This is rule-based and works well for consumables or repeat-purchase products.

Primary inputs:
- User purchase history
- Product reorder interval
- Last purchase date

Primary output:
- Reorder product suggestions

### `CartRecoveryService`

Recommends products to recover abandoned carts. It combines collaborative filtering, content similarity, and business rules such as stock, discount eligibility, and margin.

Primary inputs:
- Abandoned cart items
- User events
- Product metadata
- Business rules

Primary output:
- Cart recovery recommendations

### `UpsellRecommendationService`

Suggests higher-value alternatives to the current product or cart item. It uses business rules and content similarity to recommend better, premium, or higher-margin options.

Primary inputs:
- Current product or cart item
- Product price tiers
- Product attributes
- Margin and promotion rules

Primary output:
- Higher-value product alternatives

### `CrossSellRecommendationService`

Suggests complementary products. It uses Apriori and association rules to find products commonly purchased together but positioned as add-ons rather than bundles.

Primary inputs:
- Current product or cart items
- Historical order baskets

Primary output:
- Complementary product recommendations

## Folder Structure

```text
commercemind-ai/
  docs/
  docker/
  src/
    api/
      dependencies/
      middleware/
      routes/
      schemas/

    app/
      core/
      interfaces/
      use_cases/

    dashboard/
      assets/
      components/
      pages/

    database/
      migrations/
      repositories/
      seed/

    evaluation/
      experiments/
      metrics/
      reports/

    models/
      artifacts/
      domain/
      ml/
      schemas/
      training/

    rag/
      embeddings/
      prompts/
      retrievers/
      vector_store/

    recommendation/
      orchestration/
      personalized/
      similar_products/
      frequently_bought_together/
      customers_also_bought/
      trending_category/
      reorder_suggestions/
      cart_recovery/
      upsell/
      cross_sell/

    services/
      auth/
      catalog/
      orders/
      users/

    tests/

    utils/
      cache/
      logging/
      security/

  README.md
  requirements.txt
  config.py
  .env.example
```

## API Shape

```http
GET /api/recommendations?user_id={user_id}&product_id={product_id}&category_id={category_id}&cart_id={cart_id}
```

Recommended response shape:

```json
{
  "user_id": "user_123",
  "sections": {
    "personalized_for_you": [],
    "similar_products": [],
    "frequently_bought_together": [],
    "customers_also_bought": [],
    "trending_in_your_category": [],
    "reorder_suggestions": [],
    "cart_recovery_suggestions": [],
    "upsell_recommendations": [],
    "cross_sell_recommendations": []
  }
}
```

## Request Flow

1. Storefront calls the recommendation API with user, product, category, and cart context.
2. API validates request and forwards it to the recommendation orchestrator.
3. Orchestrator selects the required recommendation services based on page context.
4. Each service fetches features, rules, models, and historical data needed by its algorithm.
5. Services return ranked products with score metadata.
6. Orchestrator deduplicates, filters unavailable products, applies business constraints, and caches the result.
7. API returns grouped recommendation sections to the storefront.

## Design Notes

- Each recommendation type owns its service, algorithm implementation, tests, and scoring logic.
- Shared concerns such as repositories, cache, feature store access, and model registry are kept outside individual services.
- The orchestrator is responsible for composition, deduplication, fallback handling, and final response formatting.
- Offline jobs build expensive artifacts such as product vectors, user-item matrices, popularity scores, and association rules.
- Business rules stay explicit so merchandising decisions do not get hidden inside ML model code.
