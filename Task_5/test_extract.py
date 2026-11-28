from Task_5.extract import extract_facts

tests = [
    "INVOICE INV-2026-0042\nOrder ID: ORD-4521\nDate: 15 February 2026\nProduct: Laptop Bag SKU-9981\nAmount paid: Rs 499\nPayment status: Paid",
    "My app keeps crashing with Error code: E102 on 2026-03-03. I paid Rs. 1,299.50 for order ORD-7788.",
    "Error 0x80070005 and error 404, delivered on 15/02/2026, order 0RD-1234",
    "Hello, I need help",
    "Order ORD-12 and 31 February 2026",
]
for text in tests:
    print(text[:48].replace("\n", " | "))
    for key, value in extract_facts(text).items():
        if value:
            print(f"   {key}: {value}")