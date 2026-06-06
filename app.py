from flask import Flask, request, redirect, url_for, render_template
import os, sqlite3

app = Flask(__name__)
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# --- Database Setup ---
def init_db():
    conn = sqlite3.connect('hotel.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS bookings
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT, email TEXT, room TEXT, nights INTEGER, total_price REAL)''')
    conn.commit()
    conn.close()

init_db()

# --- Home Page ---
@app.route("/")
def home():
    return render_template("index.html")

# --- Upload Room Image ---
@app.route("/upload", methods=["POST"])
def upload():
    file = request.files["room_image"]
    if file:
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)
    return redirect(url_for("home"))

# --- Booking Route ---
@app.route("/book", methods=["POST"])
def book():
    name = request.form["name"]
    email = request.form["email"]
    room = request.form["room"]
    nights = int(request.form["nights"])
    days = int(request.form["days"])

    # Room prices in INR
    prices = {
        "Simple 2 Beds Room": 5000,
        "Deluxe Room": 8000,
        "Family Room": 12000,
        "Luxury Suite": 15000
    }

    # Total stay duration
    total_stay = nights + days

    # Calculate price
    total_price = prices.get(room, 0) * total_stay

    # Save booking
    conn = sqlite3.connect('hotel.db')
    c = conn.cursor()
    c.execute("INSERT INTO bookings (name,email,room,nights,total_price) VALUES (?,?,?,?,?)",
              (name, email, room, total_stay, total_price))
    conn.commit()
    conn.close()

    return f"<h2>Booking Confirmed!</h2><p>{name} booked {room} for {nights} nights and {days} days. Total stay: {total_stay}. Total: ₹{total_price}. Confirmation sent to {email}.</p>"

if __name__ == "__main__":
    app.run(debug=True)
