import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from PIL import Image, ImageTk


def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Explosive@1234",
        database="flight_management"
    )

def search_passenger():
    pid = passenger_id_entry.get()
    if not pid:
        messagebox.showwarning("Input Error", "Enter Passenger ID")
        return
    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM passenger WHERE passenger_id = %s", (pid,))
        record = cursor.fetchone()
        conn.close()
        result_text.delete(1.0, tk.END)
        if record:
            result_text.insert(tk.END, f"""
Passenger ID: {record[0]}
Name       : {record[1]}
Age        : {record[2]}
Gender     : {record[3]}
Contact    : {record[4]}
Address    : {record[5]}
""")
        else:
            result_text.insert(tk.END, "❌ Passenger not found.")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def display_table(table_name):
    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM {table_name}")
        rows = cursor.fetchall()
        columns = [i[0] for i in cursor.description]
        conn.close()

        win = tk.Toplevel(root)
        win.title(f"{table_name} Table")

        tree = ttk.Treeview(win, columns=columns, show="headings", height=20)
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor="center", width=120)
        for row in rows:
            tree.insert('', tk.END, values=row)
        tree.pack(expand=True, fill="both", padx=10, pady=10)
    except Exception as e:
        messagebox.showerror("Error", str(e))

def add_update_passenger(update=False):
    def submit():
        try:
            conn = connect_db()
            cursor = conn.cursor()
            data = (
                id_entry.get(),
                name_entry.get(),
                int(age_entry.get()),
                gender_var.get(),
                contact_entry.get(),
                address_entry.get()
            )
            if update:
                cursor.execute("""
                    UPDATE passenger SET passenger_name=%s, age=%s, gender=%s, contact=%s, address=%s
                    WHERE passenger_id=%s
                """, (data[1], data[2], data[3], data[4], data[5], data[0]))
            else:
                cursor.execute("""
                    INSERT INTO passenger (passenger_id, passenger_name, age, gender, contact, address)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, data)
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "✅ Passenger saved successfully.")
            win.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    win = tk.Toplevel(root)
    win.title("Add / Edit Passenger")
    win.configure(bg="#f4f4f4")

    labels = ["Passenger ID", "Name", "Age", "Gender", "Contact", "Address"]
    entries = []

    for i, label in enumerate(labels):
        tk.Label(win, text=label, bg="#f4f4f4", font=("Segoe UI", 10)).grid(row=i, column=0, padx=10, pady=6, sticky="e")

    id_entry = tk.Entry(win)
    name_entry = tk.Entry(win)
    age_entry = tk.Entry(win)
    gender_var = tk.StringVar(value="Male")
    gender_menu = ttk.Combobox(win, textvariable=gender_var, values=["Male", "Female", "Other"], state="readonly")
    contact_entry = tk.Entry(win)
    address_entry = tk.Entry(win)

    entries = [id_entry, name_entry, age_entry, gender_menu, contact_entry, address_entry]
    for i, entry in enumerate(entries):
        entry.grid(row=i, column=1, padx=10, pady=6)

    tk.Button(win, text="Submit", command=submit, bg="#4CAF50", fg="white", width=15).grid(row=6, columnspan=2, pady=10)

def delete_passenger():
    pid = passenger_id_entry.get()
    if not pid:
        messagebox.showwarning("Input Error", "Enter Passenger ID")
        return
    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM passenger WHERE passenger_id = %s", (pid,))
        conn.commit()
        conn.close()
        messagebox.showinfo("Deleted", f"✅ Passenger {pid} deleted successfully.")
        result_text.delete(1.0, tk.END)
    except Exception as e:
        messagebox.showerror("Error", str(e))

def view_tickets_transactions():
    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.passenger_id, p.passenger_name, t.ticket_id, t.booking_date, t.class,
                   t.departure_loc, t.arrival_loc, tr.transaction_id, tr.transaction_mode, tr.status, tr.amount
            FROM passenger p
            JOIN ticket t ON p.passenger_id = t.passenger_id
            LEFT JOIN transaction tr ON t.ticket_id = tr.ticket_id
        """)
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        conn.close()

        win = tk.Toplevel(root)
        win.title("Ticket & Transaction Details")

        tree = ttk.Treeview(win, columns=columns, show='headings', height=20)
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        for row in rows:
            tree.insert('', tk.END, values=row)
        tree.pack(expand=True, fill="both", padx=10, pady=10)

    except Exception as e:
        messagebox.showerror("Error", str(e))

# === GUI MAIN WINDOW ===
root = tk.Tk()
root.title("🛫 Flight Management System")
root.geometry("700x750")
root.configure(bg="#e6f2ff")

tk.Label(root, text="Flight Management System", font=("Helvetica", 18, "bold"), bg="#e6f2ff", fg="#003366").pack(pady=15)

frame = tk.Frame(root, bg="#e6f2ff")
frame.pack(pady=5)

tk.Label(frame, text="Passenger ID:", font=("Segoe UI", 11), bg="#e6f2ff").grid(row=0, column=0, padx=5, pady=5)
passenger_id_entry = tk.Entry(frame, font=("Segoe UI", 11))
passenger_id_entry.grid(row=0, column=1, padx=5, pady=5)

tk.Button(frame, text="Search", command=search_passenger, bg="#2196F3", fg="white", font=("Segoe UI", 10), width=12).grid(row=0, column=2, padx=5)

btn_frame = tk.Frame(root, bg="#e6f2ff")
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="Add Passenger", command=lambda: add_update_passenger(False), bg="#4CAF50", fg="white", width=18).pack(pady=4)
tk.Button(btn_frame, text="Edit Passenger", command=lambda: add_update_passenger(True), bg="#FFC107", fg="black", width=18).pack(pady=4)
tk.Button(btn_frame, text="Delete Passenger", command=delete_passenger, bg="#F44336", fg="white", width=18).pack(pady=4)
tk.Button(btn_frame, text="View Ticket & Transactions", command=view_tickets_transactions, bg="#607D8B", fg="white", width=25).pack(pady=8)

# Load the banner or airplane image
image = Image.open("banner.png")  # Or "airplane.png"
image = image.resize((600, 200), Image.Resampling.LANCZOS)
photo = ImageTk.PhotoImage(image)

# Place the image in the GUI
image_label = tk.Label(root, image=photo, bg="#e6f2ff")
image_label.image = photo  # Keep a reference
image_label.pack(pady=(10, 0))

result_text = tk.Text(root, height=8, width=70, font=("Consolas", 10), bg="#f9f9f9", fg="black", relief="groove", borderwidth=2)
result_text.pack(pady=10)

tk.Label(root, text="Select Data to View:", font=("Segoe UI", 11), bg="#e6f2ff").pack(pady=5)
table_var = tk.StringVar()
table_combo = ttk.Combobox(root, textvariable=table_var, values=["airport", "admin", "airplane", "airplane_type", "passenger", "ticket", "transaction"], state="readonly", width=25)
table_combo.pack()
tk.Button(root, text="Show Data", command=lambda: display_table(table_var.get()), bg="#9C27B0", fg="white", width=18).pack(pady=8)

root.mainloop()
