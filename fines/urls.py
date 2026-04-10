from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('user/login/', views.user_login, name='user_login'),
    path('admin/login/', views.admin_login, name='admin_login'),
    path('logout/', views.logout_view, name='logout'),

    path('user/dashboard/', views.user_dashboard, name='user_dashboard'),

    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/owners/', views.owner_list, name='owner_list'),
    path('admin/owners/add/', views.owner_create, name='owner_create'),
    path('admin/owners/<int:owner_id>/edit/', views.owner_edit, name='owner_edit'),

    path('admin/fines/', views.fine_list, name='fine_list'),
    path('admin/fines/add/', views.fine_create, name='fine_create'),
    path('admin/fines/<int:fine_id>/edit/', views.fine_edit, name='fine_edit'),
    path('admin/fines/<int:fine_id>/delete/', views.fine_delete, name='fine_delete'),
]
