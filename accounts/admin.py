from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Employee, Department


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'employee_count']
    search_fields = ['name', 'code']

    def employee_count(self, obj):
        return obj.employees.count()
    employee_count.short_description = "Nb employés"


@admin.register(Employee)
class EmployeeAdmin(UserAdmin):
    list_display = [
        'username', 'get_full_name', 'email', 'job_title',
        'department', 'manager_level', 'line_manager', 'is_active'
    ]
    list_filter = ['manager_level', 'department', 'is_active', 'is_staff']
    search_fields = ['username', 'first_name', 'last_name', 'email', 'employee_id']
    ordering = ['last_name', 'first_name']

    fieldsets = UserAdmin.fieldsets + (
        ('Informations professionnelles', {
            'fields': (
                'employee_id', 'job_title', 'department',
                'class_of_business', 'line_manager', 'manager_level',
                'phone', 'avatar', 'date_hired',
            )
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Informations professionnelles', {
            'fields': (
                'first_name', 'last_name', 'email',
                'employee_id', 'job_title', 'department',
                'line_manager', 'manager_level',
            )
        }),
    )
