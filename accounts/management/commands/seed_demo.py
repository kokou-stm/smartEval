"""
Commande Django pour peupler la base avec des données de démo.
Usage: python manage.py seed_demo
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import Employee, Department
from evaluations.models import Evaluation, Goal, BusinessTarget, LearningPlan


class Command(BaseCommand):
    help = "Peuple la base de données avec des données de démonstration"

    def handle(self, *args, **options):
        self.stdout.write("Création des départements...")
        dept_msd, _ = Department.objects.get_or_create(name="Marketing & Sales Division", code="MSD")
        dept_ops, _ = Department.objects.get_or_create(name="Operations", code="OPS")
        dept_fin, _ = Department.objects.get_or_create(name="Finance", code="FIN")

        self.stdout.write("Création de la hiérarchie...")

        # N-3 (Directeur général)
        dg, created = Employee.objects.get_or_create(
            username="dg.olanipekun",
            defaults={
                'first_name': 'Olanipekun', 'last_name': 'TOMORI',
                'email': 'o.tomori@company.com',
                'job_title': 'Directeur Général', 'department': dept_ops,
                'manager_level': Employee.ManagerLevel.N3, 'is_staff': True,
                'employee_id': 'EMP-001',
            }
        )
        if created:
            dg.set_password('demo1234')
            dg.save()

        # N-2 (Manager intermédiaire)
        n2, created = Employee.objects.get_or_create(
            username="manager.senior",
            defaults={
                'first_name': 'Sophie', 'last_name': 'MARTIN',
                'email': 's.martin@company.com',
                'job_title': 'Directeur Régional', 'department': dept_msd,
                'manager_level': Employee.ManagerLevel.N2,
                'line_manager': dg,
                'employee_id': 'EMP-002',
            }
        )
        if created:
            n2.set_password('demo1234')
            n2.save()

        # N-1 (Manager direct)
        n1, created = Employee.objects.get_or_create(
            username="manager.direct",
            defaults={
                'first_name': 'Jean', 'last_name': 'DUBOIS',
                'email': 'j.dubois@company.com',
                'job_title': 'Manager Distribution', 'department': dept_msd,
                'manager_level': Employee.ManagerLevel.N1,
                'line_manager': n2,
                'employee_id': 'EMP-003',
            }
        )
        if created:
            n1.set_password('demo1234')
            n1.save()

        # N (Employé de base — inspiré du document Shell)
        emp, created = Employee.objects.get_or_create(
            username="louis.tanoe",
            defaults={
                'first_name': 'Louis', 'last_name': 'TANOE',
                'email': 'l.tanoe@company.com',
                'job_title': 'Distribution Manager (TOGO & Benin)',
                'department': dept_msd,
                'class_of_business': 'MSD',
                'manager_level': Employee.ManagerLevel.N,
                'line_manager': n1,
                'employee_id': 'EMP-004',
                'date_hired': timezone.now().date().replace(year=2000, month=3, day=1),
            }
        )
        if created:
            emp.set_password('demo1234')
            emp.save()

        self.stdout.write("Création de l'évaluation de démonstration...")
        if not Evaluation.objects.filter(employee=emp, evaluation_year=2005).exists():
            eval_obj = Evaluation.objects.create(
                employee=emp,
                evaluation_year=2005,
                period_start='2005-01-01',
                period_end='2005-12-31',
                status=Evaluation.Status.DRAFT,
                employee_comments="Année de forte croissance pour la distribution au Togo & Bénin.",
            )

            BusinessTarget.objects.bulk_create([
                BusinessTarget(evaluation=eval_obj, name="LTIF (Lost Time Injury Frequency)", target_value="0", actual_value="0", unit="incidents", order=0),
                BusinessTarget(evaluation=eval_obj, name="TRCF (Total Recordable Case Frequency)", target_value="2.08", actual_value="2.08", unit="", order=1),
                BusinessTarget(evaluation=eval_obj, name="Spills", target_value="0 Kg", actual_value="0 Kg", unit="Kg", order=2),
                BusinessTarget(evaluation=eval_obj, name="VOCs", target_value="56 tonnes", actual_value="56 tonnes", unit="tonnes", order=3),
                BusinessTarget(evaluation=eval_obj, name="Coût unitaire S&H", target_value="-9.44$/m3", actual_value="-9.44$/m3", unit="$/m3", order=4),
                BusinessTarget(evaluation=eval_obj, name="Valeur des stocks", target_value="$4,603 mill", actual_value="$4,603 mill", unit="$", order=5),
            ])

            Goal.objects.bulk_create([
                Goal(evaluation=eval_obj, category='customer', description="Livraison des SLA et KPIs S&OP", measurement="On Time Delivery ≥ 95%, In Full (Lubrifiants) ≥ 90%", target_value="95%", weight=20, progress_q1="95% vs 90% plan", progress_q2="99% vs 90% plan", final_status="100%", achievement_score=100, order=0),
                Goal(evaluation=eval_obj, category='hsse', description="Réaliser les plans HSSE — zéro accident enregistrable", measurement="Score ≥ 90% sur 25 items RT Platform Africa", target_value="100%", weight=25, progress_q1="80%", progress_q2="1 Fatality — revu à la baisse", final_status="0 accident", achievement_score=70, order=1),
                Goal(evaluation=eval_obj, category='operational', description="Augmenter l'utilisation des camions au benchmark SOPAF", measurement="Taux d'utilisation des véhicules ≥ 80%", target_value="80%", weight=20, progress_q1="44% vs 80%", progress_q2="11%", final_status="100% cible", achievement_score=55, order=2),
                Goal(evaluation=eval_obj, category='portfolio', description="Livraison du Plan Directeur de Distribution Togo", measurement="Développer TOR et planning", target_value="100%", weight=15, progress_q1="30%", progress_q2="En révision avec DOR", final_status="90%", achievement_score=90, order=3),
                Goal(evaluation=eval_obj, category='people', description="Ressourcer et développer les rôles D clés", measurement="Plan de compétences — couverture des postes clés", target_value="100%", weight=20, progress_q1="20%", progress_q2="En cours — aucun recrutement", final_status="Transféré RH", achievement_score=50, order=4),
            ])

            LearningPlan.objects.bulk_create([
                LearningPlan(evaluation=eval_obj, requirement="Programme de Développement Exécutif", source="IDP", target_date='2005-04-30', status='planned'),
                LearningPlan(evaluation=eval_obj, requirement="Programme ER Tier 2/3 — CEDRE / France", source="IDP", target_date='2005-06-30', status='planned'),
                LearningPlan(evaluation=eval_obj, requirement="Visite du processus de blending à Rotterdam", source="Évaluation compétences", target_date='2005-09-30', status='completed', completion_notes="Réalisé en septembre 2005"),
                LearningPlan(evaluation=eval_obj, requirement="Formation DOR au Maroc", source="IDP", target_date='2005-10-31', status='completed', completion_notes="Réalisé"),
            ])

            self.stdout.write(self.style.SUCCESS(f"Évaluation de démo créée pour {emp.get_full_name()}"))

        self.stdout.write(self.style.SUCCESS("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  SmartEval — Données de démo créées !
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Comptes de connexion (mot de passe: demo1234)
  ─────────────────────────────────────────────
  Employé N    : louis.tanoe
  Manager N-1  : manager.direct
  Manager N-2  : manager.senior
  DG N-3/Admin : dg.olanipekun

  Lancez le serveur : python manage.py runserver
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""))
