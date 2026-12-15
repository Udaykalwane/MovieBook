import os

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.static import serve

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('app.urls')),

    # The demo movie posters are committed with the project. Serve only this
    # public image directory in production; do not expose uploaded user photos.
    path(
        'media/movie/<path:path>',
        serve,
        {'document_root': os.path.join(settings.MEDIA_ROOT, 'movie')},
    ),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
