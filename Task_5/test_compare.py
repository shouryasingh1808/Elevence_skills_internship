from Task_5.compare import compare_facts
from Task_5.extract import extract_facts

invoice = extract_facts("Order ID: ORD-4521\nDate: 15 February 2026\nProduct: Laptop Bag SKU-9981\nAmount paid: Rs 499")
tests = [
    "My order ORD-4521 was charged Rs 499 on 15 February 2026",
    "My order ORD-9999 was charged Rs 899 on 20 March 2026",
    "My order ORD-4521 was charged Rs 899",
    "My app crashes with error E102",
    "Hello, I need help",
]
for message in tests:
    r = compare_facts(invoice, extract_facts(message))
    print(r["status"], "| match:", r["matches"], "| conflicts:", [c["field"] for c in r["conflicts"]],
          "| unverified:", r["unverified"], "|", message)