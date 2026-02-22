from django.shortcuts import render, redirect, get_object_or_404
from django.views import generic, View
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView as BaseLoginView, LogoutView as BaseLogoutView
from django.urls import reverse_lazy
from .models import User, Task
from django import forms

# Mixins for permissions
class SuperAdminRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and (
            self.request.user.role == User.SUPER_ADMIN or self.request.user.is_superuser
        )

class AdminOrSuperAdminRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and (
            self.request.user.role in [User.ADMIN, User.SUPER_ADMIN] or self.request.user.is_superuser
        )

# Auth Views
class LoginView(BaseLoginView):
    template_name = 'admin_panel/login.html'
    redirect_authenticated_user = True
    
    def get_success_url(self):
        user = self.request.user
        if user.is_superuser or user.role in [User.SUPER_ADMIN, User.ADMIN]:
            return reverse_lazy('admin_dashboard')
        return reverse_lazy('user_dashboard')

class LogoutView(BaseLogoutView):
    next_page = reverse_lazy('admin_login')

# Dashboard
class DashboardRedirectView(LoginRequiredMixin, generic.RedirectView):
    permanent = False
    
    def get_redirect_url(self, *args, **kwargs):
        user = self.request.user
        if user.is_superuser or user.role in [User.SUPER_ADMIN, User.ADMIN]:
            return reverse_lazy('admin_dashboard')
        return reverse_lazy('user_dashboard')

class AdminDashboardView(AdminOrSuperAdminRequiredMixin, generic.TemplateView):
    template_name = 'admin_panel/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.role == User.SUPER_ADMIN or self.request.user.is_superuser:
            # Exclude both is_superuser and role=SUPER_ADMIN from regular counts
            context['users_count'] = User.objects.filter(role=User.USER).exclude(is_superuser=True).count()
            context['admins_count'] = User.objects.filter(role=User.ADMIN).exclude(is_superuser=True).count()
            context['tasks_count'] = Task.objects.count()
            context['recent_tasks'] = Task.objects.all().order_by('-created_at')[:5]
        else:
            # For Admin: views their managed users and their tasks
            managed_users = User.objects.filter(managed_by=self.request.user)
            context['users_count'] = managed_users.count()
            context['tasks_count'] = Task.objects.filter(assigned_to__in=managed_users).count()
            context['recent_tasks'] = Task.objects.filter(assigned_to__in=managed_users).order_by('-created_at')[:5]
        return context

class UserDashboardView(LoginRequiredMixin, generic.ListView):
    model = Task
    template_name = 'admin_panel/user_dashboard.html'
    context_object_name = 'tasks_list'
    
    def get_queryset(self):
        return Task.objects.filter(assigned_to=self.request.user).order_by('status', 'due_date')

class TaskCompleteForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['completion_report', 'worked_hours']
        widgets = {
            'completion_report': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['completion_report'].required = True
        self.fields['worked_hours'].required = True

class TaskCompleteView(LoginRequiredMixin, generic.UpdateView):
    model = Task
    form_class = TaskCompleteForm
    template_name = 'admin_panel/task_complete.html'
    success_url = reverse_lazy('user_dashboard')
    
    def get_queryset(self):
        # Users can only complete their own pending/in-progress tasks
        return Task.objects.filter(assigned_to=self.request.user).exclude(status=Task.COMPLETED)
    
    def form_valid(self, form):
        form.instance.status = Task.COMPLETED
        return super().form_valid(form)

# Management Views
class UserManagementView(SuperAdminRequiredMixin, generic.ListView):
    model = User
    template_name = 'admin_panel/user_management.html'
    context_object_name = 'users_list'
    
    def get_queryset(self):
        # Strictly exclude any superuser from standard user list
        return User.objects.filter(role=User.USER).exclude(is_superuser=True)

class AdminManagementView(SuperAdminRequiredMixin, generic.ListView):
    model = User
    template_name = 'admin_panel/admin_management.html'
    context_object_name = 'admins_list'
    
    def get_queryset(self):
        # Strictly exclude any superuser from admin list
        return User.objects.filter(role=User.ADMIN).exclude(is_superuser=True)

class UserCreateForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, required=False)
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'role', 'managed_by']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Managed by should only show regular admins, excluding superusers
        self.fields['managed_by'].queryset = User.objects.filter(role=User.ADMIN).exclude(is_superuser=True)
        if self.instance.pk:
            self.fields['password'].required = False
            self.fields['password'].help_text = "Leave blank to keep current password."

    def save(self, commit=True):
        user = super().save(commit=False)
        if self.cleaned_data["password"]:
            user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user

class UserCreateView(SuperAdminRequiredMixin, generic.CreateView):
    model = User
    form_class = UserCreateForm
    template_name = 'admin_panel/user_form.html'
    
    def get_initial(self):
        initial = super().get_initial()
        role = self.request.GET.get('role')
        if role in [User.ADMIN, User.USER]:
            initial['role'] = role
        return initial

    def get_success_url(self):
        if self.object.role == User.ADMIN:
            return reverse_lazy('admin_management')
        return reverse_lazy('user_management')

class UserUpdateView(SuperAdminRequiredMixin, generic.UpdateView):
    model = User
    fields = ['username', 'email', 'role', 'managed_by']
    template_name = 'admin_panel/user_form.html'
    success_url = reverse_lazy('user_management')

    def get_success_url(self):
        if self.object.role == User.ADMIN:
            return reverse_lazy('admin_management')
        return reverse_lazy('user_management')

class UserDeleteView(SuperAdminRequiredMixin, generic.DeleteView):
    model = User
    template_name = 'admin_panel/user_confirm_delete.html'
    
    def get_success_url(self):
        if self.object.role == User.ADMIN:
            return reverse_lazy('admin_management')
        return reverse_lazy('user_management')

class TaskManagementView(AdminOrSuperAdminRequiredMixin, generic.ListView):
    model = Task
    template_name = 'admin_panel/task_management.html'
    context_object_name = 'tasks_list'
    
    def get_queryset(self):
        if self.request.user.role == User.SUPER_ADMIN or self.request.user.is_superuser:
            return Task.objects.all()
        managed_users = User.objects.filter(managed_by=self.request.user)
        return Task.objects.filter(assigned_to__in=managed_users)

class TaskCreateForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'assigned_to', 'due_date']
        widgets = {
            'due_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user and user.role == User.ADMIN:
            self.fields['assigned_to'].queryset = User.objects.filter(managed_by=user, role=User.USER)

class TaskCreateView(AdminOrSuperAdminRequiredMixin, generic.CreateView):
    model = Task
    form_class = TaskCreateForm
    template_name = 'admin_panel/task_form.html'
    success_url = reverse_lazy('task_management')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs
    
    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)

class ReportListView(AdminOrSuperAdminRequiredMixin, generic.ListView):
    model = Task
    template_name = 'admin_panel/report_list.html'
    context_object_name = 'reports_list'
    
    def get_queryset(self):
        base_qs = Task.objects.filter(status=Task.COMPLETED)
        if self.request.user.role == User.SUPER_ADMIN or self.request.user.is_superuser:
            return base_qs
        managed_users = User.objects.filter(managed_by=self.request.user)
        return base_qs.filter(assigned_to__in=managed_users)
