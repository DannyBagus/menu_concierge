from django.db import models
from django.contrib.auth.models import User

class MealPlan(models.Model):
    """
    Das übergeordnete Objekt für eine Woche oder einen spezifischen Planungs-Request.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='meal_plans')
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Speichert die ursprünglichen Parameter (Personenanzahl, Vorlieben etc.)
    num_people = models.IntegerField(default=1)
    num_meals = models.IntegerField(default=7)
    user_input = models.TextField(blank=True, help_text="Spezielle Wünsche für diesen Plan")
    
    # Status, ob die Einkaufsliste bereits konsolidiert wurde
    is_finalized = models.BooleanField(default=False)

    # Fertige Einkaufsliste
    consolidated_list = models.JSONField(null=True, blank=True)

    def __str__(self):
        return f"Plan vom {self.created_at.strftime('%d.%m.%Y')} für {self.user.username}"


class Meal(models.Model):
    """
    Ein einzelnes Gericht innerhalb eines MealPlans.
    """
    meal_plan = models.ForeignKey(MealPlan, on_delete=models.CASCADE, related_name='meals')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, help_text="Kurzbeschreibung des Gerichts")
    recipe_instructions = models.TextField(blank=True)
    
    # Hilfreich für das "Swappen": Wir markieren, ob der User dieses Gericht behalten will
    is_locked = models.BooleanField(default=False)
    
    # Falls man die Reihenfolge im Wochenplan festlegen will
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.title


class Ingredient(models.Model):
    """
    Zutaten, die direkt an ein Meal geknüpft sind.
    """
    meal = models.ForeignKey(Meal, on_delete=models.CASCADE, related_name='ingredients')
    name = models.CharField(max_length=255)
    amount = models.CharField(max_length=100, help_text="z.B. 500g oder 2 Stück")
    
    # Kategorie hilft später bei der Sortierung der Einkaufsliste (Gemüse, Fleisch, etc.)
    category = models.CharField(max_length=100, blank=True)
    
    # Status für die Einkaufsliste
    is_on_shopping_list = models.BooleanField(default=True)
    is_purchased = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.amount} {self.name}"