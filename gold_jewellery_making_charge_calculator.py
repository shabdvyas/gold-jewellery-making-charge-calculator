"""Gold Jewellery Making Charge Calculator - stdlib only."""
from dataclasses import dataclass

PURITY = {"24K": 0.999, "22K": 22 / 24, "18K": 18 / 24, "14K": 14 / 24}
GST_RATE = 3.0

@dataclass
class Jewellery:
    weight_g: float
    karat: str
    rate_24k_per_g: float
    making_pct: float = 12.0
    wastage_pct: float = 0.0
    stone_cost: float = 0.0
    hallmark_fee: float = 53.0

    def gold_value(self):
        return self.weight_g * PURITY[self.karat] * self.rate_24k_per_g

    def bill(self):
        gold = self.gold_value()
        making = gold * self.making_pct / 100.0
        wastage = gold * self.wastage_pct / 100.0
        subtotal = gold + making + wastage + self.stone_cost + self.hallmark_fee
        gst = subtotal * GST_RATE / 100.0
        return {"gold_value": round(gold, 2), "making": round(making, 2),
                "wastage": round(wastage, 2), "stones": self.stone_cost,
                "hallmark": self.hallmark_fee, "subtotal": round(subtotal, 2),
                "gst_3pct": round(gst, 2), "total": round(subtotal + gst, 2)}

    def buyback_value(self, deduction_pct=2.0):
        """Shops buy back on gold value only; making/GST are lost."""
        return round(self.gold_value() * (1 - deduction_pct / 100.0), 2)

    def loss_on_resale_pct(self):
        total = self.bill()["total"]
        return round((total - self.buyback_value()) / total * 100, 1)

def compare_shops(weight, karat, rate, offers):
    results = []
    for name, making, wastage in offers:
        j = Jewellery(weight, karat, rate, making, wastage)
        results.append((name, j.bill()["total"], j.loss_on_resale_pct()))
    return sorted(results, key=lambda x: x[1])

def demo():
    rate = 7800  # Rs per gram 24K, example
    necklace = Jewellery(20, "22K", rate, making_pct=14, wastage_pct=4, stone_cost=5000)
    print(f"20g 22K necklace, 24K rate Rs{rate}/g")
    for k, v in necklace.bill().items():
        print(f"  {k:12s} Rs{v:>10,.2f}")
    print(f"Buyback today: Rs{necklace.buyback_value():,.2f} "
          f"(immediate resale loss {necklace.loss_on_resale_pct()}%)")
    print("\nShop comparison for 10g 22K bangle:")
    for name, total, loss in compare_shops(10, "22K", rate,
                                           [("Shop A", 8, 0), ("Shop B", 12, 5), ("Shop C", 18, 0), ("Shop D", 10, 2)]):
        print(f"  {name}: total Rs{total:,.2f}, resale loss {loss}%")
    for karat in PURITY:
        j = Jewellery(10, karat, rate, making_pct=10)
        print(f"10g {karat}: gold value Rs{j.gold_value():,.0f}, bill Rs{j.bill()['total']:,.0f}")
    print("Tip: negotiate making charges; wastage % is often negotiable too.")


# --- Extra utilities (usable when importing this module) ---

def format_inr(amount):
    """Format a number in Indian style, e.g. 1234567 -> Rs12,34,567."""
    sign = "-" if amount < 0 else ""
    whole = str(int(abs(round(amount))))
    if len(whole) <= 3:
        grouped = whole
    else:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        grouped = ",".join(parts + [tail])
    return f"{sign}Rs{grouped}"

def pct(part, whole, decimals=1):
    """Safe percentage helper that never divides by zero."""
    if not whole:
        return 0.0
    return round(part / whole * 100, decimals)

def clamp(value, low, high):
    """Keep a value inside an inclusive range."""
    return max(low, min(high, value))

def bar(value, maximum, width=24):
    """Small ASCII bar for terminal reports."""
    if maximum <= 0:
        return ""
    filled = int(clamp(value / maximum, 0, 1) * width)
    return "#" * filled + "-" * (width - filled)

def validate_positive(**values):
    """Raise ValueError listing any non-positive numeric inputs."""
    bad = [name for name, v in values.items() if isinstance(v, (int, float)) and v < 0]
    if bad:
        raise ValueError("Negative values not allowed: " + ", ".join(bad))
    return True

if __name__ == "__main__":
    demo()
