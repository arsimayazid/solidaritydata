from django.urls import path
from . import views

app_name = 'donations'

urlpatterns = [
    # AUTH
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('inscription/', views.inscription_view, name='inscription'),
    
    # DASHBOARD
    path('', views.dashboard, name='dashboard'),
    
    # DONS
    path('dons/', views.liste_dons, name='liste_dons'),
    path('dons/ajouter/', views.ajouter_don, name='ajouter_don'),
    
    # DONATEURS - GHA LISTE (ma 3andhomch ajouter)
    path('donateurs/', views.liste_donateurs, name='liste_donateurs'),
    
    # CAUSES
    path('cause/<int:pk>/', views.detail_cause, name='detail_cause'),
]