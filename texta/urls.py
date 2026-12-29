"""
URL configuration for texta project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from allauth.account.decorators import secure_admin_login
from django.contrib.sitemaps.views import sitemap
from django.views.generic import TemplateView
from textapp.sitemaps import CategorySitemap, StaticViewSitemap
from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import i18n_patterns

from backoffice.views import disabled_page

# Το login του admin περνάει από το allauth (όρια προσπαθειών + 2FA)
admin.autodiscover()
admin.site.login = secure_admin_login(admin.site.login)

sitemaps = {
    "static": StaticViewSitemap,
    "categories": CategorySitemap,
}

urlpatterns = [
    path(settings.ADMIN_URL, admin.site.urls),
    path('i18n/', include('django.conf.urls.i18n')),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps},
        name='django.contrib.sitemaps.views.sitemap'),
    path('robots.txt', TemplateView.as_view(
        template_name='robots.txt', content_type='text/plain')),
]

urlpatterns += i18n_patterns(
    # Ανενεργός μέχρι να τον ζητήσει ο πελάτης - ο κώδικας μένει στο project
    # path('diamorfosi/', include('configurator.urls')),
    # Κλειστές σελίδες του allauth - πρέπει να είναι ΠΡΙΝ το include του
    re_path(r'^accounts/(?:signup|email|password)/', disabled_page),
    re_path(r'^accounts/2fa/totp/deactivate/', disabled_page),
    path('accounts/', include('allauth.urls')),
    path('backoffice/', include('backoffice.urls')),
    path('', include('textapp.urls')),
)

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)