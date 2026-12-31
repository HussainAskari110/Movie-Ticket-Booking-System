import tkinter as tk
from tkinter import messagebox
from tkinter import simpledialog
import numpy as np
from tkinter import ttk
import re
from PIL import Image, ImageTk

# Queue aur booking history ko store karne ke liye numpy arrays
queue = np.array([], dtype=str)
booking_history = np.array([], dtype=str)

# Movies aur prices ko numpy arrays mein store karna
movies = np.array([
    "Forrest Gump", "A Beautiful Mind", "The Godfather",
    "Bol", "Verna",
    "Inception", "The Dark Knight", "Pulp Fiction",
    "The Shawshank Redemption", "The Matrix",
    "Gladiator", "Fight Club", "Interstellar",
    "The Social Network", "Parasite",
    "Avengers: Endgame", "Titanic", "Jurassic Park",
    "The Lion King", "Star Wars: A New Hope",
    "The Silence of the Lambs"
], dtype=str)

prices = np.array([
    500, 700, 600, 800, 750,
    900, 950, 850, 700, 800,
    600, 650, 1000, 1200, 1100,
    1300, 1400, 1600, 1700, 1800,
    1900
], dtype=int)

# Total seats aur booked seats ki initialization
total_seats = 100
booked_seats = np.array([], dtype=int)

# Har customer ke liye seat count ko track karne ke liye dictionary
customer_seat_count = {}

# Last ID ko track karne ke liye variable
last_id = 0

# ============= FILE SAVE/LOAD FUNCTIONS =============
def save_queue():
    with open("queue.txt", "w") as f:
        for record in queue:
            f.write(record + "\n")

def load_queue():
    global queue, last_id
    try:
        with open("queue.txt", "r") as f:
            queue = np.array([line.strip() for line in f.readlines()], dtype=str)
            if queue.size > 0:
                last_id = int(queue[-1].split(" - ")[0])
    except FileNotFoundError:
        queue = np.array([], dtype=str)

def save_booking_history():
    with open("booking_history.txt", "w") as f:
        for record in booking_history:
            f.write(record + "\n")

def load_booking_history():
    global booking_history
    try:
        with open("booking_history.txt", "r") as f:
            booking_history = np.array([line.strip() for line in f.readlines()], dtype=str)
    except FileNotFoundError:
        booking_history = np.array([], dtype=str)

def save_movies():
    with open("movies.txt", "w") as f:
        for i in range(len(movies)):
            f.write(f"{movies[i]}|{prices[i]}\n")

def load_movies():
    global movies, prices
    try:
        with open("movies.txt", "r") as f:
            loaded_movies = []
            loaded_prices = []
            for line in f.readlines():
                parts = line.strip().split("|")
                if len(parts) == 2:
                    loaded_movies.append(parts[0])
                    loaded_prices.append(int(parts[1]))
            if loaded_movies:
                movies = np.array(loaded_movies, dtype=str)
                prices = np.array(loaded_prices, dtype=int)
    except FileNotFoundError:
        pass

load_queue()
load_booking_history()
load_movies()

# ============= HELPER FUNCTIONS =============
def is_valid_email(email):
    regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    return re.match(regex, email) is not None

# ============= USE CASE 1: JOIN QUEUE =============
def join_queue():
    dialog = tk.Toplevel(root)
    dialog.title("Join Queue")
    dialog.geometry("400x300")
    dialog.configure(bg="#F5DEB3")

    tk.Label(dialog, text="Enter your name:", bg="#F5DEB3").pack(pady=5)
    name_entry = tk.Entry(dialog, bg="white")
    name_entry.pack(pady=5)

    tk.Label(dialog, text="Enter your email:", bg="#F5DEB3").pack(pady=5)
    email_entry = tk.Entry(dialog, bg="white")
    email_entry.pack(pady=5)

    tk.Label(dialog, text="Enter your age:", bg="#F5DEB3").pack(pady=5)
    age_entry = tk.Entry(dialog, bg="white")
    age_entry.pack(pady=5)

    def on_ok():
        name = name_entry.get()
        email = email_entry.get()
        age_str = age_entry.get()
        age = int(age_str) if age_str.isdigit() else None
        dialog.destroy()
        process_queue(name, email, age)

    tk.Button(dialog, text="OK", command=on_ok, bg="white").pack(pady=10)
    dialog.transient(root)
    dialog.grab_set()
    root.wait_window(dialog)

def process_queue(name, email, age):
    global queue, last_id
    if age is None or age < 18:
        messagebox.showerror("Error", "You must be 18 years or older to join the queue.")
        return
    if name and email:
        if not is_valid_email(email):
            messagebox.showerror("Error", "Please enter a valid email address.")
            return
        last_id += 1
        queue = np.append(queue, f"{last_id} - {name} - {email} - {age} - waiting")
        save_queue()
        messagebox.showinfo("Queue Status ", f"{name}, you have joined the queue. Position: {len(queue)} (ID: {last_id})")
    else:
        messagebox.showerror("Error", "Please provide valid name and email.")

def view_queue_status():
    if queue.size > 0:
        queue_window = tk.Toplevel(root)
        queue_window.title("Current Queue")
        queue_window.geometry("500x300")
        queue_window.config(bg="#F5DEB3")
        tree = ttk.Treeview(queue_window, columns=("ID", "Name", "Email", "Age", "Status"), show="headings")
        tree.heading("ID", text="ID")
        tree.heading("Name", text="Name")
        tree.heading("Email", text="Email")
        tree.heading("Age", text="Age")
        tree.heading("Status", text="Status")
        tree.column("ID", width=50)
        tree.column("Name", width=150)
        tree.column("Email", width=150)
        tree.column("Age", width=50)
        tree.column("Status", width=100)
        for record in queue:
            fields = record.split(" - ")
            tree.insert("", tk.END, values=(fields[0], fields[1], fields[2], fields[3], fields[4]))
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    else:
        messagebox.showinfo("Queue Status", "No one is in the queue!")

# ============= USE CASE 2 & 3 & 4: BOOK TICKET, PAYMENT, SEATS =============
def book_ticket():
    global queue, booking_history
    if queue.size == 0:
        messagebox.showerror("Error", "No one is in the queue!")
        return
    front_customer = queue[0]
    front_customer_details = front_customer.split(" - ")
    front_customer_id = int(front_customer_details[0])
    front_customer_name = front_customer_details[1]
    customer_id = simpledialog.askinteger("Confirm Booking", "Enter your customer ID:")
    name = simpledialog.askstring("Confirm Booking", "Enter your name to confirm booking:")
    if customer_id == front_customer_id and name == front_customer_name:
        booking_form = tk.Toplevel(root)
        booking_form.title("Book Your Ticket")
        booking_form.geometry("600x600")
        booking_form.configure(bg="#F5DEB3")
        movie_label = tk.Label(booking_form, text="Available Movies", font=("Times New Roman", 12), bg="#F5DEB3")
        movie_label.grid(row=0, column=0, padx=10, pady=10)
        movie_listbox = tk.Listbox(booking_form, height=20)
        for movie in movies:
            movie_listbox.insert(tk.END, movie)
        movie_listbox.grid(row=1, column=0, padx=10, pady=10)
        price_label = tk.Label(booking_form, text="Movie Prices", font=("Times New Roman", 12), bg="#F5DEB3")
        price_label.grid(row=0, column=1, padx=10, pady=10)
        price_listbox = tk.Listbox(booking_form, height=20)
        for price in prices:
            price_listbox.insert(tk.END, f"{price} PKR")
        price_listbox.grid(row=1, column=1, padx=10, pady=10)
        ticket_quantity_label = tk.Label(booking_form, text="Select Ticket Quantity", font=("Times New Roman", 12), bg="#F5DEB3")
        ticket_quantity_label.grid(row=2, column=0, padx=10, pady=10)
        ticket_quantity = tk.Spinbox(booking_form, from_=1, to=10, width=5)
        ticket_quantity.grid(row=3, column=0, padx=10, pady=10)
        payment_button = tk.Button(booking_form, text="Make Payment",
                                   command=lambda: open_payment_form(movie_listbox, ticket_quantity, booking_form), bg="white")
        payment_button.grid(row=4, column=0, padx=10, pady=20)
    else:
        messagebox.showerror("Error", f"You are not at the front of the queue. Current front: {front_customer_name}.")

def open_payment_form(movie_listbox, ticket_quantity, booking_form):
    payment_form = tk.Toplevel(root)
    payment_form.title("Payment Form")
    payment_form.geometry("400x700")
    payment_form.config(bg="#F5DEB3")
    selected_idx = movie_listbox.curselection()
    selected_movie_name = movies[selected_idx[0]]
    price = prices[selected_idx[0]]
    quantity = int(ticket_quantity.get())
    total_amount = price * quantity
    tk.Label(payment_form, text="Enter Account Number:", bg="#F5DEB3").pack(pady=10)
    account_number = tk.Entry(payment_form)
    account_number.pack(pady=10)
    tk.Label(payment_form, text="Enter Account Name:", bg="#F5DEB3").pack(pady=10)
    account_name = tk.Entry(payment_form)
    account_name.pack(pady=10)
    tk.Label(payment_form, text="Enter Account Balance:", bg="#F5DEB3").pack(pady=10)
    account_balance = tk.Entry(payment_form)
    account_balance.pack(pady=10)
    payment_method = tk.StringVar(value="EasyPaisa")
    tk.Label(payment_form, text="Select Payment Method:", bg="#F5DEB3").pack(pady=10)
    tk.Radiobutton(payment_form, text="EasyPaisa", variable=payment_method, value="EasyPaisa", bg="#F5DEB3").pack(pady=5)
    tk.Radiobutton(payment_form, text="JazzCash", variable=payment_method, value="JazzCash", bg="#F5DEB3").pack(pady=5)
    tk.Radiobutton(payment_form, text="Bank", variable=payment_method, value="Bank", bg="#F5DEB3").pack(pady=5)
    confirm_payment_button = tk.Button(payment_form, text="Confirm Payment",
                                       command=lambda: confirm_payment(account_number, account_name, account_balance, payment_method, total_amount, payment_form, booking_form, quantity, selected_movie_name, price), bg="white")
    confirm_payment_button.pack(pady=20)

def confirm_payment(account_number, account_name, account_balance, payment_method, total_amount, payment_form, booking_form, quantity, selected_movie_name, price):
    try:
        balance = float(account_balance.get())
        if balance < total_amount:
            messagebox.showerror("Error", "Insufficient balance!")
            return
        else:
            new_balance = balance - total_amount
            messagebox.showinfo("Payment", f"Payment of {total_amount} PKR made successfully via {payment_method.get()} from account {account_number.get()} of {account_name.get()}. Remaining balance: {new_balance} PKR")
            payment_form.destroy()
            booking_form.destroy()
            confirm_booking(quantity, selected_movie_name, price)
    except ValueError:
        messagebox.showerror("Error", "Please enter a valid balance.")

def open_seat_selection(quantity, name, customer_id):
    seat_selection_form = tk.Toplevel(root)
    seat_selection_form.title("Seat Selection")
    seat_selection_form.geometry("400x300")
    seat_selection_form.config(bg="#F5DEB3")
    tk.Label(seat_selection_form, text=f"{name}, you have booked {quantity} tickets.", font=("Arial", 12), bg="#F5DEB3").pack(pady=10)
    seat_grid = tk.Frame(seat_selection_form)
    seat_grid.pack(pady=10)
    seats = []
    for i in range(total_seats):
        seat = tk.Button(seat_grid, text=f"Seat {i+1}", width=10, command=lambda i=i: select_seat(i, seat_selection_form, quantity, name, customer_id), bg="white")
        seat.grid(row=i//10, column=i%10, padx=5, pady=5)
        seats.append(seat)
    for seat in booked_seats:
        if seat < len(seats):
            seats[seat].config(state="disabled", bg="gray")

def select_seat(seat_number, seat_selection_form, quantity, name, customer_id):
    global booked_seats, customer_seat_count
    if customer_id not in customer_seat_count:
        customer_seat_count[customer_id] = 0
    if customer_seat_count[customer_id] < quantity:
        booked_seats = np.append(booked_seats, seat_number)
        customer_seat_count[customer_id] += 1
        messagebox.showinfo("Seat Selection", f"Seat {seat_number + 1} has been booked by {name}!")
        if customer_seat_count[customer_id] == quantity:
            messagebox.showinfo("Booking Complete", f"{name}, you have booked your required seats: {quantity} according to your tickets.")
            seat_selection_form.destroy()
    else:
        messagebox.showerror("Error", f"{name} has already booked the required number of seats!")

def confirm_booking(quantity, selected_movie_name, price):
    global queue, booking_history
    front_customer = queue[0]
    front_customer_details = front_customer.split(" - ")
    customer_id = int(front_customer_details[0])
    name = front_customer_details[1]
    queue = np.delete(queue, 0)
    save_queue()
    booking_history = np.append(booking_history, f"{customer_id} - {name} - {selected_movie_name} - {quantity} - {price * quantity} PKR - booked")
    save_booking_history()
    messagebox.showinfo("Booking Status", f"{name}, your booking has been confirmed!")
    open_seat_selection(quantity, name, customer_id)

# ============= USE CASE 5: BOOKING HISTORY (ADMIN) =============
def view_booking_history():
    history_window = tk.Toplevel(root)
    history_window.title("Booking History")
    history_window.geometry("600x400")
    history_window.config(bg="#F5DEB3")
    tree = ttk.Treeview(history_window, columns=("Customer ID", "Customer", "Movie", "Quantity", "Amount", "Status"), show="headings")
    tree.heading("Customer ID", text="Customer ID")
    tree.heading("Customer", text="Customer")
    tree.heading("Movie", text="Movie")
    tree.heading("Quantity", text="Quantity")
    tree.heading("Amount", text="Amount")
    tree.heading("Status", text="Status")
    tree.column("Customer ID", width=100)
    tree.column("Customer", width=150)
    tree.column("Movie", width=150)
    tree.column("Quantity", width=100)
    tree.column("Amount", width=100)
    tree.column("Status", width=100)
    for record in booking_history:
        fields = record.split(" - ")
        values = [field for field in fields if field]
        tree.insert("", tk.END, values=values)
    tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    clear_all_button = tk.Button(history_window, text="Clear All Bookings", command=lambda: clear_all_bookings(tree), bg="white")
    clear_all_button.pack(pady=10)
    search_button = tk.Button(history_window, text="Search Bookings by Customer ID", command=search_bookings_by_customer_id, bg="white")
    search_button.pack(pady=10)
    cancel_button = tk.Button(history_window, text="Cancel Any Booking", command=lambda: cancel_booking(tree), bg="white")
    cancel_button.pack(pady=10)

def display_booking_history(customer_history):
    history_window = tk.Toplevel(root)
    history_window.title("Customer Booking History")
    history_window.geometry("600x400")
    history_window.config(bg="#F5DEB3")
    tree = ttk.Treeview(history_window, columns=("Customer ID", "Customer", "Movie", "Quantity", "Amount", "Status"), show="headings")
    tree.heading("Customer ID", text="Customer ID")
    tree.heading("Customer", text="Customer")
    tree.heading("Movie", text="Movie")
    tree.heading("Quantity", text="Quantity")
    tree.heading("Amount", text="Amount")
    tree.heading("Status", text="Status")
    tree.column("Customer ID", width=100)
    tree.column("Customer", width=150)
    tree.column("Movie", width=150)
    tree.column("Quantity", width=100)
    tree.column("Amount", width=100)
    tree.column("Status", width=100)
    for record in customer_history:
        fields = record.split(" - ")
        values = [field for field in fields if field]
        tree.insert("", tk.END, values=values)
    tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

def view_customer_booking_history():
    customer_id = simpledialog.askinteger("Customer Booking History", "Enter your customer ID:")
    if customer_id:
        customer_history = [record for record in booking_history if int(record.split(" - ")[0]) == customer_id]
        if customer_history:
            display_booking_history(customer_history)
        else:
            messagebox.showinfo("Customer Booking History", "No bookings found for this customer.")
    else:
        messagebox.showerror("Error", "Please enter your customer ID.")

def view_seats():
    seat_selection_form = tk.Toplevel(root)
    seat_selection_form.title("Available Seats")
    seat_selection_form.geometry("400x300")
    seat_selection_form.config(bg="#F5DEB3")
    seat_grid = tk.Frame(seat_selection_form)
    seat_grid.pack(pady=10)
    seats = []
    for i in range(total_seats):
        seat = tk.Button(seat_grid, text=f"Seat {i+1}", width=10, bg="white")
        seat.grid(row=i//10, column=i%10, padx=5, pady=5)
        seats.append(seat)
    for seat in booked_seats:
        if seat < len(seats):
            seats[seat].config(state="disabled", bg="gray")
    available_seats_count = total_seats - booked_seats.size
    available_seats_label = tk.Label(seat_selection_form, text=f"Available Seats: {available_seats_count}", font=("Arial", 12), bg="#F5DEB3")
    available_seats_label.pack(pady=10)

def clear_all_bookings(tree):
    global booking_history
    booking_history = np.array([], dtype=str)
    save_booking_history()
    for item in tree.get_children():
        tree.delete(item)
    messagebox.showinfo("Success", "All bookings have been cleared!")

def search_bookings_by_customer_id():
    customer_id = simpledialog.askinteger("Search Booking", "Enter Customer ID:")
    if customer_id is not None:
        customer_history = [record for record in booking_history if int(record.split(" - ")[0]) == customer_id]
        if customer_history:
            display_booking_history(customer_history)
        else:
            messagebox.showinfo("Search Result", "No bookings found for this customer ID.")

def cancel_booking(tree):
    global booking_history
    customer_id = simpledialog.askinteger("Cancel Booking", "Enter Customer ID:")
    if customer_id is not None:
        booking_to_cancel = simpledialog.askstring("Cancel Booking", "Enter the movie name to cancel:")
        updated_history = []
        booking_found = False
        for record in booking_history:
            if (int(record.split(" - ")[0]) == customer_id and booking_to_cancel in record):
                booking_found = True
                continue
            updated_history.append(record)
        if booking_found:
            booking_history = np.array(updated_history, dtype=str)
            save_booking_history()
            for item in tree.get_children():
                tree.delete(item)
            for record in booking_history:
                fields = record.split(" - ")
                values = [field for field in fields if field]
                tree.insert("", tk.END, values=values)
            messagebox.showinfo("Success", "Booking has been canceled.")
        else:
            messagebox.showinfo("Error", "No matching booking found.")

def clear_queue():
    if queue.size > 0:
        queue_window = tk.Toplevel(root)
        queue_window.title("Clear Queue")
        queue_window.geometry("600x500")
        queue_window.config(bg="#F5DEB3")
        tree = ttk.Treeview(queue_window, columns=("ID", "Name", "Email", "Age", "Status"), show="headings")
        tree.heading("ID", text="ID")
        tree.heading("Name", text="Name")
        tree.heading("Email", text="Email")
        tree.heading("Age", text="Age")
        tree.heading("Status", text="Status")
        tree.column("ID", width=50)
        tree.column("Name", width=150)
        tree.column("Email", width=150)
        tree.column("Age", width=50)
        tree.column("Status", width=100)
        for record in queue:
            fields = record.split(" - ")
            tree.insert("", tk.END, values=(fields[0], fields[1], fields[2], fields[3], fields[4]))
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        def clear_selected():
            global queue
            selected_item = tree.selection()
            if selected_item:
                for item in selected_item:
                    tree.delete(item)
                    index = int(tree.item(item)["values"][0]) - 1
                    queue = np.delete(queue, index)
                save_queue()
                messagebox.showinfo("Success", "Selected customers have been removed from the queue.")
            else:
                messagebox.showerror("Error", "Please select a customer to delete.")
        clear_button = tk.Button(queue_window, text="Clear Selected", command=clear_selected, bg="white")
        clear_button.pack(pady=10)
        def clear_all():
            global queue
            queue = np.array([], dtype=str)
            save_queue()
            messagebox.showinfo("Queue Cleared", "The queue has been cleared!")
            tree.delete(*tree.get_children())
        clear_all_button = tk.Button(queue_window, text="Clear All", command=clear_all, bg="white")
        clear_all_button.pack(pady=10)
    else:
        messagebox.showinfo("Queue Status", "The queue is empty!")

# ============= USE CASE 6: MAINTAIN CUSTOMER INFORMATION (NEW) =============
def manage_customers():
    """Admin can view, update, and delete customer records from queue and history"""
    manage_window = tk.Toplevel(root)
    manage_window.title("Manage Customer Information")
    manage_window.geometry("800x500")
    manage_window.config(bg="#F5DEB3")
    
    tk.Label(manage_window, text="Customer Management", font=("Times New Roman", 16), bg="#F5DEB3").pack(pady=10)
    
    # Notebook for tabs
    notebook = ttk.Notebook(manage_window)
    notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    # Tab 1: Queue Customers
    queue_frame = tk.Frame(notebook, bg="#F5DEB3")
    notebook.add(queue_frame, text="Queue Customers")
    
    # Treeview for queue customers
    queue_tree = ttk.Treeview(queue_frame, columns=("ID", "Name", "Email", "Age", "Status"), show="headings")
    queue_tree.heading("ID", text="ID")
    queue_tree.heading("Name", text="Name")
    queue_tree.heading("Email", text="Email")
    queue_tree.heading("Age", text="Age")
    queue_tree.heading("Status", text="Status")
    queue_tree.column("ID", width=50)
    queue_tree.column("Name", width=150)
    queue_tree.column("Email", width=200)
    queue_tree.column("Age", width=50)
    queue_tree.column("Status", width=100)
    queue_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    # Load queue customers
    def refresh_queue_tree():
        for item in queue_tree.get_children():
            queue_tree.delete(item)
        for record in queue:
            fields = record.split(" - ")
            queue_tree.insert("", tk.END, values=(fields[0], fields[1], fields[2], fields[3], fields[4]))
    
    refresh_queue_tree()
    
    # Queue customer buttons frame
    queue_btn_frame = tk.Frame(queue_frame, bg="#F5DEB3")
    queue_btn_frame.pack(pady=10)
    
    def update_customer():
        selected = queue_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select a customer to update.")
            return
        values = queue_tree.item(selected[0])["values"]
        customer_id = values[0]
        
        update_dialog = tk.Toplevel(manage_window)
        update_dialog.title("Update Customer")
        update_dialog.geometry("300x250")
        update_dialog.config(bg="#F5DEB3")
        
        tk.Label(update_dialog, text="Name:", bg="#F5DEB3").pack(pady=5)
        name_entry = tk.Entry(update_dialog)
        name_entry.insert(0, values[1])
        name_entry.pack(pady=5)
        
        tk.Label(update_dialog, text="Email:", bg="#F5DEB3").pack(pady=5)
        email_entry = tk.Entry(update_dialog)
        email_entry.insert(0, values[2])
        email_entry.pack(pady=5)
        
        tk.Label(update_dialog, text="Age:", bg="#F5DEB3").pack(pady=5)
        age_entry = tk.Entry(update_dialog)
        age_entry.insert(0, values[3])
        age_entry.pack(pady=5)
        
        def save_update():
            global queue
            new_name = name_entry.get()
            new_email = email_entry.get()
            new_age = age_entry.get()
            if not is_valid_email(new_email):
                messagebox.showerror("Error", "Invalid email!")
                return
            try:
                new_age_int = int(new_age)
                if new_age_int < 18:
                    messagebox.showerror("Error", "Age must be 18 or above!")
                    return
            except ValueError:
                messagebox.showerror("Error", "Invalid age!")
                return
            
            # Update in queue
            for i, record in enumerate(queue):
                if record.startswith(f"{customer_id} - "):
                    queue[i] = f"{customer_id} - {new_name} - {new_email} - {new_age} - waiting"
                    break
            save_queue()
            refresh_queue_tree()
            update_dialog.destroy()
            messagebox.showinfo("Success", "Customer updated successfully!")
        
        tk.Button(update_dialog, text="Save", command=save_update, bg="white").pack(pady=10)
    
    def delete_customer_from_queue():
        selected = queue_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select a customer to delete.")
            return
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this customer from queue?"):
            global queue
            values = queue_tree.item(selected[0])["values"]
            customer_id = values[0]
            for i, record in enumerate(queue):
                if record.startswith(f"{customer_id} - "):
                    queue = np.delete(queue, i)
                    break
            save_queue()
            refresh_queue_tree()
            messagebox.showinfo("Success", "Customer deleted from queue!")
    
    tk.Button(queue_btn_frame, text="Update Customer", command=update_customer, bg="white").pack(side=tk.LEFT, padx=5)
    tk.Button(queue_btn_frame, text="Delete from Queue", command=delete_customer_from_queue, bg="white").pack(side=tk.LEFT, padx=5)
    
    # Tab 2: Booking History Customers
    history_frame = tk.Frame(notebook, bg="#F5DEB3")
    notebook.add(history_frame, text="Booking History")
    
    history_tree = ttk.Treeview(history_frame, columns=("ID", "Name", "Movie", "Quantity", "Amount", "Status"), show="headings")
    history_tree.heading("ID", text="Customer ID")
    history_tree.heading("Name", text="Customer Name")
    history_tree.heading("Movie", text="Movie")
    history_tree.heading("Quantity", text="Quantity")
    history_tree.heading("Amount", text="Amount")
    history_tree.heading("Status", text="Status")
    history_tree.column("ID", width=80)
    history_tree.column("Name", width=120)
    history_tree.column("Movie", width=150)
    history_tree.column("Quantity", width=80)
    history_tree.column("Amount", width=80)
    history_tree.column("Status", width=80)
    history_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def refresh_history_tree():
        for item in history_tree.get_children():
            history_tree.delete(item)
        for record in booking_history:
            fields = record.split(" - ")
            history_tree.insert("", tk.END, values=(fields[0], fields[1], fields[2], fields[3], fields[4], fields[5]))
    
    refresh_history_tree()
    
    def delete_booking():
        selected = history_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select a booking to delete.")
            return
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this booking?"):
            global booking_history
            values = history_tree.item(selected[0])["values"]
            customer_id = values[0]
            movie_name = values[2]
            updated_history = []
            for record in booking_history:
                if not (record.startswith(f"{customer_id} - ") and movie_name in record):
                    updated_history.append(record)
            booking_history = np.array(updated_history, dtype=str)
            save_booking_history()
            refresh_history_tree()
            messagebox.showinfo("Success", "Booking deleted successfully!")
    
    tk.Button(history_frame, text="Delete Booking", command=delete_booking, bg="white").pack(pady=10)

# ============= USE CASE 7: MAINTAIN MOVIE CATALOG (NEW) =============
def manage_movies():
    """Admin can add, update, and delete movies from catalog"""
    manage_window = tk.Toplevel(root)
    manage_window.title("Manage Movie Catalog")
    manage_window.geometry("600x500")
    manage_window.config(bg="#F5DEB3")
    
    tk.Label(manage_window, text="Movie Catalog Management", font=("Times New Roman", 16), bg="#F5DEB3").pack(pady=10)
    
    # Treeview for movies
    tree_frame = tk.Frame(manage_window, bg="#F5DEB3")
    tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    movie_tree = ttk.Treeview(tree_frame, columns=("Movie Name", "Price"), show="headings")
    movie_tree.heading("Movie Name", text="Movie Name")
    movie_tree.heading("Price", text="Price (PKR)")
    movie_tree.column("Movie Name", width=300)
    movie_tree.column("Price", width=150)
    movie_tree.pack(fill=tk.BOTH, expand=True)
    
    def refresh_movie_tree():
        for item in movie_tree.get_children():
            movie_tree.delete(item)
        for i in range(len(movies)):
            movie_tree.insert("", tk.END, values=(movies[i], prices[i]))
    
    refresh_movie_tree()
    
    # Buttons frame
    btn_frame = tk.Frame(manage_window, bg="#F5DEB3")
    btn_frame.pack(pady=10)
    
    def add_movie():
        add_dialog = tk.Toplevel(manage_window)
        add_dialog.title("Add Movie")
        add_dialog.geometry("300x150")
        add_dialog.config(bg="#F5DEB3")
        
        tk.Label(add_dialog, text="Movie Name:", bg="#F5DEB3").pack(pady=5)
        name_entry = tk.Entry(add_dialog)
        name_entry.pack(pady=5)
        
        tk.Label(add_dialog, text="Price (PKR):", bg="#F5DEB3").pack(pady=5)
        price_entry = tk.Entry(add_dialog)
        price_entry.pack(pady=5)
        
        def save_movie():
            global movies, prices
            movie_name = name_entry.get().strip()
            try:
                movie_price = int(price_entry.get())
                if movie_name and movie_price > 0:
                    if movie_name in movies:
                        messagebox.showerror("Error", "Movie already exists!")
                        return
                    movies = np.append(movies, movie_name)
                    prices = np.append(prices, movie_price)
                    save_movies()
                    refresh_movie_tree()
                    add_dialog.destroy()
                    messagebox.showinfo("Success", f"Movie '{movie_name}' added successfully!")
                else:
                    messagebox.showerror("Error", "Please enter valid movie name and price!")
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid price!")
        
        tk.Button(add_dialog, text="Add", command=save_movie, bg="white").pack(pady=10)
    
    def update_movie():
        selected = movie_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select a movie to update.")
            return
        values = movie_tree.item(selected[0])["values"]
        old_name = values[0]
        old_price = values[1]
        
        update_dialog = tk.Toplevel(manage_window)
        update_dialog.title("Update Movie")
        update_dialog.geometry("300x150")
        update_dialog.config(bg="#F5DEB3")
        
        tk.Label(update_dialog, text="Movie Name:", bg="#F5DEB3").pack(pady=5)
        name_entry = tk.Entry(update_dialog)
        name_entry.insert(0, old_name)
        name_entry.pack(pady=5)
        
        tk.Label(update_dialog, text="Price (PKR):", bg="#F5DEB3").pack(pady=5)
        price_entry = tk.Entry(update_dialog)
        price_entry.insert(0, old_price)
        price_entry.pack(pady=5)
        
        def save_update():
            global movies, prices
            new_name = name_entry.get().strip()
            try:
                new_price = int(price_entry.get())
                if new_name and new_price > 0:
                    # Find index and update
                    for i in range(len(movies)):
                        if movies[i] == old_name:
                            movies[i] = new_name
                            prices[i] = new_price
                            break
                    save_movies()
                    refresh_movie_tree()
                    update_dialog.destroy()
                    messagebox.showinfo("Success", "Movie updated successfully!")
                else:
                    messagebox.showerror("Error", "Please enter valid movie name and price!")
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid price!")
        
        tk.Button(update_dialog, text="Save", command=save_update, bg="white").pack(pady=10)
    
    def delete_movie():
        selected = movie_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select a movie to delete.")
            return
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this movie?"):
            global movies, prices
            values = movie_tree.item(selected[0])["values"]
            movie_name = values[0]
            for i in range(len(movies)):
                if movies[i] == movie_name:
                    movies = np.delete(movies, i)
                    prices = np.delete(prices, i)
                    break
            save_movies()
            refresh_movie_tree()
            messagebox.showinfo("Success", f"Movie '{movie_name}' deleted successfully!")
    
    tk.Button(btn_frame, text="Add Movie", command=add_movie, bg="white").pack(side=tk.LEFT, padx=5)
    tk.Button(btn_frame, text="Update Movie", command=update_movie, bg="white").pack(side=tk.LEFT, padx=5)
    tk.Button(btn_frame, text="Delete Movie", command=delete_movie, bg="white").pack(side=tk.LEFT, padx=5)

# ============= UI FUNCTIONS =============
def show_thank_you_message():
    thank_you_window = tk.Toplevel(root)
    thank_you_window.title("Thank You")
    thank_you_window.geometry("400x200")
    thank_you_window.config(bg="#F5DEB3")
    thank_you_label = tk.Label(thank_you_window, text="Thank you for booking, Awaiting for your feedback!", font=("Times New Roman", 16), wraplength=350)
    thank_you_label.pack(pady=50)

def update_background(image_path, label):
    try:
        bg_image = Image.open(image_path)
        bg_image = bg_image.resize((label.winfo_width(), label.winfo_height()), Image.Resampling.LANCZOS)
        bg_photo = ImageTk.PhotoImage(bg_image)
        label.configure(image=bg_photo)
        label.image = bg_photo
    except:
        pass

def open_customer_form():
    customer_form = tk.Toplevel(root)
    customer_form.title("Customer Panel")
    customer_form.geometry("400x400")
    bg_label = tk.Label(customer_form)
    bg_label.place(relwidth=1, relheight=1)
    update_background("customerbg.PNG", bg_label)
    tk.Label(customer_form, text="Customer Panel", font=("Times New Roman", 16), bg="white").pack(pady=10)
    tk.Button(customer_form, text="Join Queue", command=join_queue, bg="white").pack(pady=10)
    tk.Button(customer_form, text="Book Ticket", command=book_ticket, bg="white").pack(pady=10)
    tk.Button(customer_form, text="View Queue Status", command=view_queue_status, bg="white").pack(pady=10)
    tk.Button(customer_form, text="View Seats", command=view_seats, bg="white").pack(pady=10)
    tk.Button(customer_form, text="Customer Booking History", command=view_customer_booking_history, bg="white").pack(pady=10)
    tk.Button(customer_form, text="Exit", command=lambda: [show_thank_you_message(), customer_form.destroy()], bg="white").pack(pady=10)
    customer_form.bind("<Configure>", lambda e: update_background("customerbg.PNG", bg_label))

def open_admin_form():
    admin_form = tk.Toplevel(root)
    admin_form.title("Admin Panel")
    admin_form.geometry("400x500")
    bg_label = tk.Label(admin_form)
    bg_label.place(relwidth=1, relheight=1)
    update_background("adminbg.PNG", bg_label)
    tk.Label(admin_form, text="Admin Panel", font=("Times New Roman", 16), bg="white").pack(pady=10)
    tk.Button(admin_form, text="View Booking History", command=view_booking_history, bg="white").pack(pady=10)
    tk.Button(admin_form, text="Clear Queue", command=clear_queue, bg="white").pack(pady=10)
    tk.Button(admin_form, text="Manage Customer Information", command=manage_customers, bg="white").pack(pady=10)  # NEW
    tk.Button(admin_form, text="Manage Movie Catalog", command=manage_movies, bg="white").pack(pady=10)  # NEW
    tk.Button(admin_form, text="Exit", command=admin_form.destroy, bg="white").pack(pady=10)
    admin_form.bind("<Configure>", lambda e: update_background("adminbg.PNG", bg_label))

def admin_login():
    password = simpledialog.askstring("Admin Login", "Enter admin password:", show="*")
    if password == "admin123":
        open_admin_form()
    else:
        messagebox.showerror("Error", "Invalid password!")

# ============= MAIN APPLICATION =============
root = tk.Tk()
root.title("Movie Ticket Booking System")
root.geometry("400x400")
bg_label = tk.Label(root)
bg_label.place(relwidth=1, relheight=1)
update_background("mainmenu.png", bg_label)
tk.Label(root, text="Movie Ticket Booking System", font=("Times New Roman", 20), bg="white").pack(pady=20)
tk.Button(root, text="Customer Panel", command=open_customer_form, bg="white").pack(pady=20)
tk.Button(root, text="Admin Panel", command=admin_login, bg="white").pack(pady=20)
root.bind("<Configure>", lambda e: update_background("mainmenu.png", bg_label))

def save_last_id():
    with open("last_id.txt", "w") as f:
        f.write(str(last_id))

root.protocol("WM_DELETE_WINDOW", lambda: [save_last_id(), root.destroy()])
root.mainloop()