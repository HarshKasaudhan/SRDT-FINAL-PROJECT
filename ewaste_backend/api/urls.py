from django.urls import path
from . import views

urlpatterns = [
    # auth
   # path("auth/signup/", views.signup),
    #path("auth/login/", views.login_view),
    path("auth/logout/", views.logout_view),
    path("auth/me/", views.me),
    path('api/auth/login/', views.login_view, name='api-login'),
    path('api/auth/signup/', views.signup, name='api-signup'),

    # core
    path("products/", views.products_list),
    path("cart/", views.cart),               # GET/POST/DELETE
    path("checkout/", views.checkout),       # POST
    path("wallet/", views.wallet_view),      # GET
    path("redeem/", views.redeem),           # POST
    path("contact/", views.contact),         # POST
]
