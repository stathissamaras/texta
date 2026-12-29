from django.urls import path

from . import views

app_name = "backoffice"

urlpatterns = [
        path("", views.DashboardView.as_view(), name="dashboard"),

        # Φωτογραφίες σελίδων
        path("images/", views.SiteImageListView.as_view(), name="site_image_list"),
        path("images/<slug:key>/", views.SiteImageUpdateView.as_view(), name="site_image_update"),
        path("images/<slug:key>/restore/", views.SiteImageRestoreView.as_view(),
                name="site_image_restore"),

        # Κείμενα σελίδων
        path("texts/", views.TextListView.as_view(), name="text_list"),
        path("texts/<slug:section>/", views.TextSectionView.as_view(), name="text_section"),
        path("texts/<slug:section>/reset/", views.TextSectionResetView.as_view(),
                name="text_section_reset"),

        # Κατηγορίες
        path("categories/", views.CategoryListView.as_view(), name="category_list"),
        path("categories/<int:pk>/", views.CategoryUpdateView.as_view(), name="category_update"),
        path("categories/<int:pk>/images/<slug:photo>/", views.CategoryImageView.as_view(),
                name="category_image"),

        # Προϊόντα
        path("products/", views.ProductListView.as_view(), name="product_list"),
        path("products/new/<int:category>/", views.ProductCreateView.as_view(),
                name="product_create"),
        path("products/<int:pk>/", views.ProductUpdateView.as_view(), name="product_update"),
        path("products/<int:pk>/delete/", views.ProductDeleteView.as_view(), name="product_delete"),
        path("products/<int:pk>/move/<slug:direction>/", views.ProductMoveView.as_view(),
                name="product_move"),

        # Επισκέπτες
        path("messages/", views.MessageListView.as_view(), name="message_list"),
        path("messages/<int:pk>/", views.MessageDetailView.as_view(), name="message_detail"),
        path("messages/<int:pk>/handled/", views.MessageHandledView.as_view(),
                name="message_handled"),
        path("messages/<int:pk>/delete/", views.MessageDeleteView.as_view(), name="message_delete"),
        path("newsletter/", views.SubscriberListView.as_view(), name="subscriber_list"),
        path("newsletter/<int:pk>/delete/", views.SubscriberDeleteView.as_view(),
                name="subscriber_delete"),
        path("stats/", views.StatsView.as_view(), name="stats"),

        # Δειγματολόγιο
        path("swatches/", views.SwatchListView.as_view(), name="swatch_list"),
        path("swatches/new/<slug:collection>/", views.SwatchCreateView.as_view(),
                name="swatch_create"),
        path("swatches/<int:pk>/", views.SwatchUpdateView.as_view(), name="swatch_update"),
        path("swatches/<int:pk>/delete/", views.SwatchDeleteView.as_view(), name="swatch_delete"),
        path("swatches/<int:pk>/move/<slug:direction>/", views.SwatchMoveView.as_view(),
                name="swatch_move"),
]