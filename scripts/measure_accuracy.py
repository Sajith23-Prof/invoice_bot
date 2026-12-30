"""Compares what the AI reads with the answer sheet. Run: python -m scripts.measure_accuracy"""
import json
from decimal import Decimal
from pathlib import Path

from bot import extractor

answers = json.loads(Path("data/answer_sheet.json").read_text(encoding="utf-8"))
correct = total = 0

for filename, answer in answers.items():
    expected = answer["fields"]
    total += len(expected)
    try:
        found = extractor.extract_invoice(f"data/invoices/{filename}").model_dump(mode="json")
    except Exception as error:
        print(f"{filename}: could not be read ({type(error).__name__})")
        continue
    for name, value in expected.items():
        if name in ("amount", "vat", "total"):
            same = Decimal(found[name]) == Decimal(value)
        else:
            same = found[name].strip() == value
        correct += same
        if not same:
            print(f"{filename}: {name} should be {value}, but AI read {found[name]}")

print(f"\nField accuracy: {correct}/{total} = {correct / total:.1%} on {len(answers)} synthetic invoices")
