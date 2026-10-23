
print("Welcome to Kiran Bank")

balance = 10000

print("Opening Balance: ₹", balance)

while True:
    print("\n1. Check Balance")
    print("2. Deposit Money")
    print("3. Withdraw Money")
    print("4. Exit")

    choice = input("Enter choice: ")

    if choice == "1":
        print("Current Balance: ₹", balance)

    elif choice == "2":
        amount = float(input("Enter deposit amount: ₹"))

        if amount > 0:
            balance = balance + amount
            print("Deposit successful.")
            print("Updated Balance: ₹", balance)
        else:
            print("Invalid amount! Deposit must be greater than 0.")

    elif choice == "3":
        amount = float(input("Enter withdrawal amount: ₹"))

        if amount <= 0:
            print("Invalid amount! Withdrawal must be greater than 0.")
        elif amount <= balance:
            balance = balance - amount
            print("Withdrawal successful.")
            print("Updated Balance: ₹", balance)
        else:
            print("Transaction failed: Insufficient balance.")
            print("Current Balance: ₹", balance)

    elif choice == "4":
        print("Thank you for banking with us. Goodbye!")
        break

    else:
        print("Invalid choice! Please select 1, 2, 3, or 4.")


#OUTPUT:

# Welcome to Kiran Bank
# Opening Balance: ₹ 10000

# 1. Check Balance
# 2. Deposit Money
# 3. Withdraw Money
# 4. Exit
# Enter choice: 2
# Enter deposit amount: ₹1500
# Deposit successful.
# Updated Balance: ₹ 11500.0

# 1. Check Balance
# 2. Deposit Money
# 3. Withdraw Money
# 4. Exit
# Enter choice: 1
# Current Balance: ₹ 11500.0

# 1. Check Balance
# 2. Deposit Money
# 3. Withdraw Money
# 4. Exit
# Enter choice: 4
# Thank you for banking with us. Goodbye!
