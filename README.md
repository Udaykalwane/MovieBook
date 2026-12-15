# MovieBook

A Django-powered movie ticket booking web application. Visitors can explore movies, create an account, view movie details, and complete a demonstration booking flow.

<p align="center">
  <a href="https://moviebook-udaykalwane.onrender.com/"><strong>Live Demo</strong></a>
  ·
  <a href="https://github.com/Udaykalwane/MovieBook"><strong>Source Code</strong></a>
</p>

> **Portfolio demo:** bookings are simulated for demonstration. No real ticket payment or paid ticket issuance is provided.

## Screenshots

| Homepage | Offers |
|---|---|
| ![MovieBook homepage](homepages.png) | ![Offers page](Offers.png) |

![About page](About.png)

## Features

- User registration and login.
- Browse the movie catalogue and view movie details.
- Movie ticket booking demonstration flow.
- Booking history in the **My Bookings** area.
- Booking confirmation with a reference.
- Responsive interface.
- Hosted public demo on Render.

## Technology Stack

| Layer | Tools |
|---|---|
| Backend | Python, Django |
| Frontend | HTML, CSS, JavaScript |
| Deployment | Render, Gunicorn, WhiteNoise |
| Supporting libraries | python-dotenv, Pillow |
| Database | Django database backend; PostgreSQL support packages included |

## Run Locally

**Requirements:** Python and Git.

```powershell
git clone https://github.com/Udaykalwane/MovieBook.git
cd MovieBook
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create a local `.env` file and configure the environment variables required by the project. Use a private Django secret key and never commit credentials.

```powershell
python manage.py migrate
python manage.py runserver
```

Open **http://127.0.0.1:8000/** for local development. Recruiters and other visitors can use the [public MovieBook demo](https://moviebook-udaykalwane.onrender.com/).

## Demo Limitations

- The booking flow is for portfolio demonstration only.
- Online payment processing is not configured.
- A demo booking confirmation should not be treated as a paid cinema ticket.
- The free hosted service may take a short time to wake up after inactivity.

## Skills Demonstrated

Django views and URL routing, user authentication, database-backed application flows, frontend integration, environment-based configuration, and deployment with Gunicorn and Render.

## Author

**Uday Kalwane** · [GitHub](https://github.com/Udaykalwane)
