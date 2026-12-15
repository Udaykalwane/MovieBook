# MovieBook

A movie ticket booking web application built with Django. Users can browse movies, create an account, sign in, view movie details, and make demo bookings.

## Live Demo

**[Open MovieBook](https://moviebook-udaykalwane.onrender.com)**

> This is a portfolio demonstration. Ticket bookings are simulated; no real payment is collected.

## Screenshots

### Homepage
![MovieBook Homepage](homepages.png)

### Offers
![MovieBook Offers Page](Offers.png)

### About
![MovieBook About Page](About.png)

## Features

- User registration and login
- Browse available movies and view movie details
- Movie ticket booking flow
- View booking history in **My Bookings**
- Demo booking confirmation with a booking reference
- Responsive web interface
- Production deployment with Render

## Tech Stack

- **Backend:** Python, Django
- **Frontend:** HTML, CSS, JavaScript
- **Deployment:** Render, Gunicorn, WhiteNoise
- **Supporting packages:** python-dotenv, Pillow
- **Database support:** PostgreSQL driver and database URL configuration packages are included

## Run Locally

1. Clone the repository:

   ```bash
   git clone https://github.com/Udaykalwane/MovieBook.git
   cd MovieBook
   ```

2. Create and activate a virtual environment:

   **Windows (PowerShell):**
   ```powershell
   python -m venv venv
   .\\venv\\Scripts\\Activate.ps1
   ```

   **macOS / Linux:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Configure the environment variables required by the project in a local `.env` file. Do not commit secret keys, passwords, or API credentials.

5. Apply migrations and start the development server:

   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

6. Open **http://127.0.0.1:8000/** in your browser to access the local development version.

   **For recruiters and other visitors:** use the [public MovieBook demo](https://moviebook-udaykalwane.onrender.com/).

## Demo Booking Note

The live portfolio demo confirms bookings without processing a payment. The confirmation is for demonstration purposes only and does not represent a paid ticket.

## Repository

[View the source code on GitHub](https://github.com/Udaykalwane/MovieBook)
