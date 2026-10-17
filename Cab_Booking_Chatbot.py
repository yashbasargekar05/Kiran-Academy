
import random

# Predefined routes
routes = {
    1: ("Pune Station", "Shivajinagar", 5),
    2: ("Swargate", "Kothrud", 8),
    3: ("Hinjawadi", "Wakad", 10)
}

# Cab rates per km
rates = {
    1: 12,  # Auto
    2: 18,  # Sedan
    3: 25   # SUV
}

while True:
    print("\n===== CAB BOOKING CHATBOT =====")
    print("1. Book Ride")
    print("2. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":

        print("\nChoose Cab Type:")
        print("1. Auto - Rs.12/km")
        print("2. Sedan - Rs.18/km")
        print("3. SUV - Rs.25/km")

        cab = input("Select cab type: ")

        if cab not in ["1", "2", "3"]:
            print("Invalid cab choice!")
            continue

        cab = int(cab)

        print("\nAvailable Routes:")
        for number, route in routes.items():
            print(number, ".", route[0], "to", route[1],
                  "-", route[2], "km")

        route_choice = input("Select route number: ")

        if route_choice not in ["1", "2", "3"]:
            print("Invalid route choice!")
            continue

        route_choice = int(route_choice)

        source, destination, distance = routes[route_choice]
        rate = rates[cab]
        fare = distance * rate

        print("\n===== BOOKING DETAILS =====")
        print("Cab Type:", ["", "Auto", "Sedan", "SUV"][cab])
        print("Source:", source)
        print("Destination:", destination)
        print("Distance:", distance, "km")
        print("Rate: Rs.", rate, "/km")
        print("Total Fare: Rs.", fare)

        print("\n1. Confirm & Share OTP")
        print("2. Cancel Ride")

        confirm = input("Enter your choice: ")

        if confirm == "1":
            otp = random.randint(1000, 9999)
            print("\nYour 4-digit OTP is:", otp)
            print("Booking Confirmed!")
            print("OTP shared. Cancellation is not allowed.")
            print("Have a safe journey!")

        elif confirm == "2":
            print("Ride cancelled successfully.")
            print("No OTP generated.")

        else:
            print("Invalid choice. Returning to main menu.")

    elif choice == "2":
        print("Thank you for using Cab Booking Chatbot!")
        break

    else:
        print("Invalid menu choice. Please try again.")



# ===== CAB BOOKING CHATBOT =====
# 1. Book Ride
# 2. Exit
# Enter your choice: 1

# Choose Cab Type:
# 1. Auto - Rs.12/km
# 2. Sedan - Rs.18/km
# 3. SUV - Rs.25/km
# Select cab type: 2

# Available Routes:
# 1 . Pune Station to Shivajinagar - 5 km
# 2 . Swargate to Kothrud - 8 km
# 3 . Hinjawadi to Wakad - 10 km
# Select route number: 3

# ===== BOOKING DETAILS =====
# Cab Type: Sedan
# Source: Hinjawadi
# Destination: Wakad
# Distance: 10 km
# Rate: Rs. 18 /km
# Total Fare: Rs. 180

# 1. Confirm & Share OTP
# 2. Cancel Ride
# Enter your choice: 1

# Your 4-digit OTP is: 4821
# Booking Confirmed!
# OTP shared. Cancellation is not allowed.
# Have a safe journey!