from mlxtend.preprocessing import TransactionEncoder
from mlxtend.frequent_patterns import fpgrowth
from mlxtend.frequent_patterns import association_rules

import pandas as pd


class AprioriEngine:

    def __init__(self):

        self.frequent_itemsets = None
        self.rules = None

    def fit(
        self,
        transactions,
        min_support=0.001,
        min_confidence=0.20,
    ):

        if not transactions:
            self.rules = pd.DataFrame()
            return self.rules

        print("Encoding Transactions...")

        basket_sizes = [len(t) for t in transactions]

        print("=" * 80)
        print("BASKET ANALYSIS")
        print("=" * 80)

        print(f"Total Transactions : {len(transactions)}")
        print(f"Average Basket Size: {sum(basket_sizes)/len(basket_sizes):.2f}")
        print(f"Minimum Basket Size: {min(basket_sizes)}")
        print(f"Maximum Basket Size: {max(basket_sizes)}")

        from collections import Counter

        print(Counter(basket_sizes))
        from collections import Counter

        counter = Counter()

        for transaction in transactions:
            counter.update(transaction)

        print("=" * 80)
        print("TOP 30 PURCHASED PRODUCTS")
        print("=" * 80)

        for product_id, count in counter.most_common(30):
            print(product_id, count)
        encoder = TransactionEncoder()

        encoded = encoder.fit(transactions).transform(transactions)

        dataframe = pd.DataFrame(
            encoded,
            columns=encoder.columns_,
        )

        print("Running Apriori...")

        self.frequent_itemsets = fpgrowth(
        dataframe,
        min_support=min_support,
        use_colnames=True,
    )

        if self.frequent_itemsets.empty:

            print("No frequent itemsets found.")

            self.rules = pd.DataFrame()

            return self.rules

        print("Generating Association Rules...")

        self.rules = association_rules(
        df=self.frequent_itemsets,
        num_itemsets=len(self.frequent_itemsets),
        metric="confidence",
        min_threshold=min_confidence,
    )
        print("=" * 80)
        print("TOP 20 ASSOCIATION RULES")
        print("=" * 80)

        print(
            self.rules[
                [
                    "antecedents",
                    "consequents",
                    "support",
                    "confidence",
                    "lift",
                ]
            ].sort_values(
                by="lift",
                ascending=False,
            ).head(20)
        )

        if self.rules.empty:
            print("No association rules generated.")

        else:
            print(f"Rules Generated : {len(self.rules)}")
        print("=" * 80)
        print("FREQUENT ITEMSETS")
        print("=" * 80)

        self.frequent_itemsets["length"] = (
            self.frequent_itemsets["itemsets"].apply(len)
        )

        print(
            self.frequent_itemsets["length"]
            .value_counts()
            .sort_index()
        )
        return self.rules