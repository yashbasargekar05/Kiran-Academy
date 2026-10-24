
from abc import ABC, abstractmethod


# Abstraction
class Passenger(ABC):
    def __init__(self, name, age):
        self._name = name
        self._age = age

    @abstractmethod
    def get_discount(self):
        pass

    def get_type(self):
        return self.__class__.__name__.replace("Passenger", "")


# Inheritance and Polymorphism
class RegularPassenger(Passenger):
    def get_discount(self):
        return 0.0


class StudentPassenger(Passenger):
    def get_discount(self):
        return 0.10


# Flight class
class Flight:
    def __init__(self, code, airline, source, destination,
                 seats, base_fare):
        self.code = code
        self.airline = airline
        self.source = source
        self.destination = destination
        self.__available_seats = seats
        self.base_fare = base_fare

    def get_available_seats(self):
        return self.__available_seats

    def book_seats(self, count):
        if count <= self.__available_seats:
            self.__available_seats -= count
            return True
        return False

    def display(self):
        print(
            f"{self.code} | {self.airline} | "
            f"{self.source} to {self.destination} | "
            f"Seats: {self.__available_seats} | "
            f"Fare: Rs.{self.base_fare:,.2f}"
        )


# Booking class
class Booking:
    def __init__(self, booking_id, flight, passenger,
                 tickets, subtotal, discount, total):
        self.booking_id = booking_id
        self.flight = flight
        self.passenger = passenger
        self.tickets = tickets
        self.subtotal = subtotal
        self.discount = discount
        self.total = total

    def display(self):
        print("\n========== BOOKING SUMMARY ==========")
        print("Booking ID:", self.booking_id)
        print("Flight:", self.flight.code)
        print("Route:", self.flight.source, "to",
              self.flight.destination)
        print("Passenger:", self.passenger._name)
        print("Passenger type:", self.passenger.get_type())
        print("Age:", self.passenger._age)
        print("Tickets:", self.tickets)
        print(f"Base fare per ticket: Rs.{self.flight.base_fare:,.2f}")
        print(f"Subtotal: Rs.{self.subtotal:,.2f}")
        print(f"Discount: Rs.{self.discount:,.2f}")
        print(f"Final amount: Rs.{self.total:,.2f}")
        print("======================================")


# Main system class
class FlightBookingSystem:
    def __init__(self):
        self.flights = [
            Flight("PN101", "Air India", "Pune", "Delhi",
                   20, 4000),
            Flight("PN102", "IndiGo", "Mumbai", "Bengaluru",
                   30, 3500),
            Flight("PN103", "Akasa Air", "Pune", "Hyderabad",
                   25, 3000)
        ]
        self.bookings = []
        self.booking_counter = 1001

    def display_flights(self):
        print("\n========== AVAILABLE FLIGHTS ==========")
        for flight in self.flights:
            flight.display()

    def find_flight(self, code):
        for flight in self.flights:
            if flight.code.lower() == code.lower():
                return flight
        return None

    def book_flight(self):
        code = input("Enter flight code: ").strip()
        flight = self.find_flight(code)

        if flight is None:
            print("Booking failed: Invalid flight code.")
            return

        name = input("Enter passenger name: ").strip()
        if not name:
            print("Booking failed: Passenger name cannot be blank.")
            return

        try:
            age = int(input("Enter age: "))
            if age <= 0:
                print("Booking failed: Age must be greater than 0.")
                return

            print("1. Regular Passenger")
            print("2. Student Passenger")
            passenger_type = input("Passenger type: ").strip()

            if passenger_type == "1":
                passenger = RegularPassenger(name, age)
            elif passenger_type == "2":
                passenger = StudentPassenger(name, age)
            else:
                print("Booking failed: Invalid passenger type.")
                return

            tickets = int(input("Enter number of tickets: "))
            if tickets <= 0:
                print("Booking failed: Tickets must be greater than 0.")
                return

        except ValueError:
            print("Booking failed: Please enter valid numbers.")
            return

        if tickets > flight.get_available_seats():
            print("Booking failed: Not enough seats available.")
            print("Available seats:",
                  flight.get_available_seats())
            print("No booking was created.")
            return

        subtotal = flight.base_fare * tickets
        discount = subtotal * passenger.get_discount()
        total = subtotal - discount

        # Update seats only after all validations succeed
        flight.book_seats(tickets)

        booking = Booking(
            f"BK{self.booking_counter}",
            flight, passenger, tickets,
            subtotal, discount, total
        )

        self.bookings.append(booking)
        self.booking_counter += 1

        print("\nBooking confirmed!")
        booking.display()

    def view_booking(self):
        if not self.bookings:
            print("No bookings found.")
            return

        self.bookings[-1].display()

    def run(self):
        while True:
            print("\n====== KIRAN AIR BOOKING ======")
            print("1. View Flights")
            print("2. Book Flight")
            print("3. View Booking")
            print("4. Exit")

            choice = input("Enter choice: ").strip()

            if choice == "1":
                self.display_flights()
            elif choice == "2":
                self.book_flight()
            elif choice == "3":
                self.view_booking()
            elif choice == "4":
                print("Thank you for using Kiran Air Booking!")
                break
            else:
                print("Invalid choice. Please try again.")


if __name__ == "__main__":
    system = FlightBookingSystem()
    system.run()


# OUTPUT:

# ====== KIRAN AIR BOOKING ======
# 1. View Flights
# 2. Book Flight
# 3. View Booking
# 4. Exit
# Enter choice: 1

# ========== AVAILABLE FLIGHTS ==========
# PN101 | Air India | Pune to Delhi | Seats: 20 | Fare: Rs.4,000.00
# PN102 | IndiGo | Mumbai to Bengaluru | Seats: 30 | Fare: Rs.3,500.00
# PN103 | Akasa Air | Pune to Hyderabad | Seats: 25 | Fare: Rs.3,000.00

# ====== KIRAN AIR BOOKING ======
# 1. View Flights
# 2. Book Flight
# 3. View Booking
# 4. Exit
# Enter choice: 2

# Enter flight code: PN101
# Enter passenger name: Asha Patil
# Enter age: 21
# 1. Regular Passenger
# 2. Student Passenger
# Passenger type: 2
# Enter number of tickets: 2

# Booking confirmed!

# ========== BOOKING SUMMARY ==========
# Booking ID: BK1001
# Flight: PN101
# Route: Pune to Delhi
# Passenger: Asha Patil
# Passenger type: Student
# Age: 21
# Tickets: 2
# Base fare per ticket: Rs.4,000.00
# Subtotal: Rs.8,000.00
# Discount: Rs.800.00
# Final amount: Rs.7,200.00
# ======================================

# ====== KIRAN AIR BOOKING ======
# 1. View Flights
# 2. Book Flight
# 3. View Booking
# 4. Exit
# Enter choice: 3

# ========== BOOKING SUMMARY ==========
# Booking ID: BK1001
# Flight: PN101
# Route: Pune to Delhi
# Passenger: Asha Patil
# Passenger type: Student
# Age: 21
# Tickets: 2
# Base fare per ticket: Rs.4,000.00
# Subtotal: Rs.8,000.00
# Discount: Rs.800.00
# Final amount: Rs.7,200.00
# ======================================

# ====== KIRAN AIR BOOKING ======
# 1. View Flights
# 2. Book Flight
# 3. View Booking
# 4. Exit
# Enter choice: 4

# Thank you for using Kiran Air Booking!