from datetime import time, timedelta

from django.db import migrations
from django.utils import timezone


def seed_demo_movies(apps, schema_editor):
    Movie = apps.get_model("app", "Movie")

    # Do not mix sample records into a database that already has real movies.
    if Movie.objects.exists():
        return

    first_show_date = timezone.now().date() + timedelta(days=7)
    demo_movies = [
        {
            "title": "Freddy",
            "description": "A dentist's quiet life takes an unexpected turn after he falls in love.",
            "price": "180.00",
            "date": first_show_date,
            "time": time(10, 0),
            "banner": "movie/movie-3.jpg",
        },
        {
            "title": "Pushpa 2: The Rule",
            "description": "Pushpa Raj faces new challenges as his influence continues to grow.",
            "price": "220.00",
            "date": first_show_date,
            "time": time(13, 0),
            "banner": "movie/movie-5.jpg",
        },
        {
            "title": "777 Charlie",
            "description": "A lonely man's life changes after he forms a special bond with a dog named Charlie.",
            "price": "160.00",
            "date": first_show_date,
            "time": time(16, 0),
            "banner": "movie/movie-9.jpg",
        },
        {
            "title": "Raees",
            "description": "A bootlegger builds his empire while a police officer tries to stop him.",
            "price": "150.00",
            "date": first_show_date,
            "time": time(19, 0),
            "banner": "movie/movie-10.jpg",
        },
        {
            "title": "Dangal",
            "description": "A former wrestler trains his daughters to become competitive wrestlers.",
            "price": "170.00",
            "date": first_show_date + timedelta(days=1),
            "time": time(10, 0),
            "banner": "movie/movie-11.jpg",
        },
        {
            "title": "Karnan",
            "description": "A young man stands up for his community in the face of injustice.",
            "price": "180.00",
            "date": first_show_date + timedelta(days=1),
            "time": time(13, 0),
            "banner": "movie/movie-12.jpg",
        },
        {
            "title": "Major",
            "description": "A biographical action drama inspired by the life of Major Sandeep Unnikrishnan.",
            "price": "200.00",
            "date": first_show_date + timedelta(days=1),
            "time": time(16, 0),
            "banner": "movie/movie-13.jpg",
        },
        {
            "title": "RRR",
            "description": "An epic action drama following two revolutionaries in pre-independence India.",
            "price": "220.00",
            "date": first_show_date + timedelta(days=1),
            "time": time(19, 0),
            "banner": "movie/movie-14.jpg",
        },
        {
            "title": "Sita Ramam",
            "description": "An anonymous letter brings a lieutenant into an unforgettable love story.",
            "price": "190.00",
            "date": first_show_date + timedelta(days=2),
            "time": time(18, 0),
            "banner": "movie/movie-16.jpg",
        },
    ]

    for movie in demo_movies:
        Movie.objects.create(**movie)


class Migration(migrations.Migration):
    dependencies = [
        ("app", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_demo_movies, migrations.RunPython.noop),
    ]
