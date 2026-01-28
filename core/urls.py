from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('generate/', views.generate_plan, name='generate_plan'),
    # WICHTIG: Der Name muss exakt 'swap_meal' sein
    path('swap/<int:meal_id>/', views.swap_meal, name='swap_meal'),
    path('load/<int:plan_id>/', views.load_plan, name='load_plan'),
    path('finalize/<int:plan_id>/', views.finalize_plan, name='finalize_plan'),
    path('export-pdf/<int:plan_id>/', views.export_plan_pdf, name='export_plan_pdf'),
]