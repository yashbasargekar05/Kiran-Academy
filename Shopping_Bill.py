
def calculateElectronicsGST(a, b):
    return (a + b) + (a + b) * 18 / 100


def calculateFashionGST(c, d):
    return (c + d) + (c + d) * 13 / 100


def calculateFoodGST(e):
    return e + e * 7 / 100


def totalBill(a, b, c, d, e):
    return (calculateElectronicsGST(a, b)
            + calculateFashionGST(c, d)
            + calculateFoodGST(e))


def calculateDiscountedBill(a, b, c, d, e):
    total = totalBill(a, b, c, d, e)
    discount = total * 20 / 100
    return total - discount


# Sample test values
a = 100
b = 100
c = 100
d = 100
e = 100

total = totalBill(a, b, c, d, e)
discount = total * 20 / 100
final_amount = calculateDiscountedBill(a, b, c, d, e)

print(f"Total after GST = ₹{total:.2f}")
print(f"Discount = ₹{discount:.2f}")
print(f"Final payable amount = ₹{final_amount:.2f}")



# Total after GST = ₹569.00
# Discount = ₹113.80
# Final payable amount = ₹455.20