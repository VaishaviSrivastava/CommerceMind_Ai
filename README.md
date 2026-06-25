# CommerceMind AI

CommerceMind AI is a modular ecommerce intelligence platform for product recommendations, RAG-powered shopping assistance, analytics dashboards, and model evaluation.

## Architecture

The project follows clean architecture principles:

- `app/` contains application core, use cases, and interface contracts.
- `api/` exposes HTTP routes, middleware, and request dependencies.
- `models/` contains domain entities, API schemas, and ML model abstractions.
- `database/` owns persistence, migrations, seed data, and repository implementations.
- `services/` contains business services for ecommerce domains such as users, catalog, orders, and auth.
- `recommendation/` contains independent recommendation services and orchestration.
- `rag/` contains retrieval, embeddings, vector store, and prompt components.
- `dashboard/` contains admin and analytics dashboard code.
- `utils/` contains shared infrastructure helpers.
- `evaluation/` contains metrics, experiments, and reports.
- `docker/` contains deployment assets.
- `src/` is the application root. All implementation packages live inside it.

## Folder Structure

```text
Commerce_Mind AI/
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

## Setup

```bash
python -m venv .venv
pip install -r requirements.txt
copy .env.example .env
```

Run the API:

```bash
PYTHONPATH=src uvicorn app.main:app --reload
```

## Recommendation Modules

Each recommendation type has its own service module:

- Personalized For You
- Similar Products
- Frequently Bought Together
- Customers Also Bought
- Trending In Your Category
- Reorder Suggestions
- Cart Recovery Suggestions
- Upsell Recommendations
- Cross-Sell Recommendations

The orchestration layer combines these services into storefront-ready recommendation sections.
