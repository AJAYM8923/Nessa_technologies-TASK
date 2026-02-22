from django.urls import path
from . import admin_views

urlpatterns = [
    path('login/', admin_views.LoginView.as_view(), name='admin_login'),
    path('logout/', admin_views.LogoutView.as_view(), name='admin_logout'),
    path('', admin_views.DashboardRedirectView.as_view(), name='dashboard_redirect'),
    path('admin-dashboard/', admin_views.AdminDashboardView.as_view(), name='admin_dashboard'),
    path('user-dashboard/', admin_views.UserDashboardView.as_view(), name='user_dashboard'),
    path('tasks/<int:pk>/complete/', admin_views.TaskCompleteView.as_view(), name='task_complete'),
    path('users/', admin_views.UserManagementView.as_view(), name='user_management'),
    path('users/create/', admin_views.UserCreateView.as_view(), name='user_create'),
    path('users/<int:pk>/update/', admin_views.UserUpdateView.as_view(), name='user_update'),
    path('users/<int:pk>/delete/', admin_views.UserDeleteView.as_view(), name='user_delete'),
    path('admins/', admin_views.AdminManagementView.as_view(), name='admin_management'),
    path('tasks/', admin_views.TaskManagementView.as_view(), name='task_management'),
    path('tasks/create/', admin_views.TaskCreateView.as_view(), name='task_create'),
    path('reports/', admin_views.ReportListView.as_view(), name='report_list'),
]
