from django.urls import path

from .views import DashboardView, SiteImageListView, SiteImageRestoreView, SiteImageUpdateView

app_name = "backoffice"

urlpatterns = [
    path("", DashboardView.as_view(), name="dashboard"),

    # Φωτογραφίες σελίδων
    path("images/", SiteImageListView.as_view(), name="site_image_list"),
    path("images/<slug:key>/", SiteImageUpdateView.as_view(), name="site_image_update"),
    path("images/<slug:key>/restore/", SiteImageRestoreView.as_view(), name="site_image_restore"),
]