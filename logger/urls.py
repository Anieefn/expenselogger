from django.urls import path
from .views import index,signup,book,spend_dashboard,edit_entry,logout
urlpatterns = [
    path('', index, name='login'),
    path('signup/',signup,name='signup'),
    path('home/<int:userid>/', book, name='home'),
    path('dashboard/<int:userid>/', spend_dashboard, name='spend_dashboard'),
path('edit/<int:userid>/<int:entry_id>/', edit_entry, name='edit_entry'),
path('logout/',logout,name='logout'),

]