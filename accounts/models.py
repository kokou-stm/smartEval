from django.contrib.auth.models import AbstractUser
from django.db import models


class Department(models.Model):
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True)

    class Meta:
        verbose_name = "Département"
        ordering = ['name']

    def __str__(self):
        return self.name


class Employee(AbstractUser):
    class ManagerLevel(models.TextChoices):
        N = 'N', 'N (Employé)'
        N1 = 'N-1', 'N-1 (Manager direct)'
        N2 = 'N-2', 'N-2 (Manager intermédiaire)'
        N3 = 'N-3', 'N-3 (Manager senior)'

    employee_id = models.CharField(max_length=50, unique=True, blank=True, null=True)
    job_title = models.CharField(max_length=200, blank=True)
    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='employees'
    )
    class_of_business = models.CharField(max_length=100, blank=True)
    line_manager = models.ForeignKey(
        'self', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='direct_reports'
    )
    manager_level = models.CharField(
        max_length=10, choices=ManagerLevel.choices, default=ManagerLevel.N
    )
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    date_hired = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = "Employé"
        verbose_name_plural = "Employés"
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return self.get_full_name() or self.username

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    def get_hierarchy_chain(self):
        chain = []
        manager = self.line_manager
        while manager and len(chain) < 3:
            chain.append(manager)
            manager = manager.line_manager
        return chain

    def get_subordinates_recursive(self):
        subordinates = list(self.direct_reports.all())
        for sub in self.direct_reports.all():
            subordinates.extend(sub.get_subordinates_recursive())
        return subordinates


class RegistrationRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'En attente'
        APPROVED = 'approved', 'Approuvé'
        REJECTED = 'rejected', 'Refusé'

    first_name = models.CharField(max_length=150, verbose_name="Prénom")
    last_name = models.CharField(max_length=150, verbose_name="Nom")
    email = models.EmailField(unique=True, verbose_name="Email")
    phone = models.CharField(max_length=20, blank=True, verbose_name="Téléphone")
    job_title = models.CharField(max_length=200, blank=True, verbose_name="Poste souhaité")
    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name="Département"
    )
    password_hash = models.CharField(max_length=255)

    # Champs remplis par l'admin lors de l'approbation
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING,
        verbose_name="Statut"
    )
    assigned_level = models.CharField(
        max_length=10, choices=Employee.ManagerLevel.choices,
        default=Employee.ManagerLevel.N, verbose_name="Niveau hiérarchique"
    )
    assigned_manager = models.ForeignKey(
        Employee, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name="Manager direct assigné"
    )
    rejection_reason = models.TextField(blank=True, verbose_name="Motif de refus")
    reviewed_by = models.ForeignKey(
        Employee, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='reviewed_registrations', verbose_name="Traité par"
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Demande d'inscription"
        verbose_name_plural = "Demandes d'inscription"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email}) — {self.get_status_display()}"
