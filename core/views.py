from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from .services import AIService
from .models import MealPlan, Meal, Ingredient
from io import BytesIO
import re
from django.template.loader import get_template
from xhtml2pdf import pisa

def index(request):
    # Initialisiere history als leere Liste für Gäste
    history = []
    
    # Nur wenn der User eingeloggt ist, suchen wir in der Datenbank
    if request.user.is_authenticated:
        history = MealPlan.objects.filter(user=request.user).order_by('-created_at')
    
    return render(request, 'core/index.html', {
        'history': history
    })

@login_required
def generate_plan(request):
    """Erstellt einen neuen Menüplan mithilfe der gewählten KI."""
    if request.method == "POST":
        num_people = request.POST.get('num_people', 2)
        num_meals = request.POST.get('num_meals', 3)
        user_input = request.POST.get('user_input', '')

        ai_service = AIService()
        try:
            # KI generiert Rohdaten
            data = ai_service.generate_menu(num_people, num_meals, user_input)
        except Exception as e:
            return HttpResponse(f'<div class="p-4 bg-red-100 text-red-700 rounded-2xl border border-red-200">KI-Fehler: {str(e)}</div>')

        # Plan in der DB anlegen
        plan = MealPlan.objects.create(
            user=request.user,
            num_people=num_people,
            num_meals=num_meals,
            user_input=user_input
        )

        # Mahlzeiten und Zutaten speichern
        for m in data['meals']:
            meal_obj = Meal.objects.create(
                meal_plan=plan,
                title=m['title'],
                description=m['description'],
                recipe_instructions=m['recipe']
            )
            for ing in m['ingredients']:
                Ingredient.objects.create(
                    meal=meal_obj,
                    name=ing['name'],
                    amount=ing['amount'],
                    category=ing.get('category', 'Sonstiges')
                )

        # HTMX: Rückgabe des Partials für die Menükarten
        return render(request, 'core/partials/meal_cards.html', {'plan': plan})

    return HttpResponse("Method not allowed", status=405)

@login_required
def swap_meal(request, meal_id):
    """Tauscht ein einzelnes Gericht gegen eine KI-Alternative aus."""
    old_meal = get_object_or_404(Meal, id=meal_id)
    plan = old_meal.meal_plan
    
    # Kontext für die KI sammeln (Vermeidung von Dubletten)
    existing_titles = [m.title for m in plan.meals.exclude(id=meal_id)]
    context_str = ", ".join(existing_titles)
    
    ai_service = AIService()
    try:
        data = ai_service.swap_single_meal(
            old_meal.title, 
            plan.num_people, 
            plan.user_input, 
            context_str
        )
        new_meal_data = data['meals'][0]
        
        # Altes Meal löschen (Cascade löscht auch alte Ingredients)
        old_meal.delete()
        
        # Neues Meal anlegen
        new_meal = Meal.objects.create(
            meal_plan=plan,
            title=new_meal_data['title'],
            description=new_meal_data['description'],
            recipe_instructions=new_meal_data['recipe']
        )
        
        for ing in new_meal_data['ingredients']:
            Ingredient.objects.create(
                meal=new_meal,
                name=ing['name'],
                amount=ing['amount'],
                category=ing.get('category', 'Sonstiges')
            )
        
        # Da wir den konsolidierten Cache nun ungültig gemacht haben, leeren wir ihn
        plan.consolidated_list = None
        plan.save()

        return render(request, 'core/partials/meal_card.html', {'meal': new_meal})
    
    except Exception as e:
        return HttpResponse(f'<div class="text-red-500 text-xs">Swap fehlgeschlagen: {str(e)}</div>')

@login_required
def finalize_plan(request, plan_id):
    """Erstellt die konsolidierte Einkaufsliste via KI mit Caching."""
    plan = get_object_or_404(MealPlan, id=plan_id, user=request.user)

    # 1. Cache-Check: Wurde die Liste für diesen Plan schon mal berechnet?
    if plan.consolidated_list:
        return render(request, 'core/partials/shopping_list.html', {
            'plan': plan,
            'shopping_list': plan.consolidated_list
        })

    # 2. KI-Konsolidierung: Alle Zutaten sammeln
    ingredients = Ingredient.objects.filter(meal__meal_plan=plan)
    raw_text = "\n".join([f"- {i.name}: {i.amount} ({i.category})" for i in ingredients])
    
    ai_service = AIService()
    try:
        data = ai_service.consolidate_shopping_list(raw_text)
        shopping_list = data.get('consolidated_list', [])
        
        # 3. Ergebnis in DB cachen
        plan.consolidated_list = shopping_list
        plan.save()
        
    except Exception as e:
        # Fehlermeldung via Partial zurückgeben
        return render(request, 'core/partials/error_message.html', {
            'message': "KI-Limit erreicht oder Fehler. Bitte versuche es in einer Minute erneut."
        })

    return render(request, 'core/partials/shopping_list.html', {
        'plan': plan,
        'shopping_list': shopping_list
    })

@login_required
def load_plan(request, plan_id):
    """HTMX-View: Lädt einen alten Plan aus der Sidebar in den Hauptbereich."""
    plan = get_object_or_404(MealPlan, id=plan_id, user=request.user)
    return render(request, 'core/partials/meal_cards.html', {
        'plan': plan
    })

def export_plan_pdf(request, plan_id):
    plan = get_object_or_404(MealPlan, id=plan_id, user=request.user)
    
    meals_data = []
    for meal in plan.meals.all():
        # Schritt 1: Wir splitten den Text überall dort, wo eine Zahl mit Punkt folgt (z.B. " 2. ")
        # Der Regex r'\s*\d+[\.\)]\s+' findet "1. ", " 2. ", "1) " etc.
        raw_parts = re.split(r'\s*\d+[\.\)]\s+', meal.recipe_instructions)
        
        # Schritt 2: Leere Einträge entfernen und Text säubern
        steps = [s.strip() for s in raw_parts if s.strip()]
        
        # Falls der Split oben nicht gegriffen hat (weil keine Nummern da waren), 
        # probieren wir es klassisch per Zeilenumbruch
        if len(steps) <= 1:
            steps = [s.strip() for s in meal.recipe_instructions.split('\n') if s.strip()]

        meals_data.append({
            'title': meal.title,
            'description': meal.description,
            'ingredients': meal.ingredients.all(),
            'steps': steps
        })

    template = get_template('core/pdf_template.html')
    html = template.render({
        'plan': plan,
        'meals': meals_data  # Wir geben die aufbereiteten Daten weiter
    })
    
    result = BytesIO()
    # WICHTIG: utf-8 Encoding für die Umlaute
    pdf = pisa.pisaDocument(BytesIO(html.encode("utf-8")), result, encoding='utf-8')
    
    if not pdf.err:
        response = HttpResponse(result.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="Menueplan_{plan.id}.pdf"'
        return response
    
    return HttpResponse("Fehler beim Erstellen des PDFs", status=500)