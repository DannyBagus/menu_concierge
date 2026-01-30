from django.contrib import admin
from .models import MealPlan, Meal, Ingredient

class IngredientInline(admin.TabularInline):
    model = Ingredient
    extra = 0
    fields = ('name', 'amount', 'category', 'is_on_shopping_list')

class MealInline(admin.StackedInline):
    model = Meal
    extra = 0
    show_change_link = True  # Erlaubt den Klick zum detaillierten Meal-Admin
    fields = ('title', 'order', 'is_locked')

@admin.register(MealPlan)
class MealPlanAdmin(admin.ModelAdmin):
    # Spalten in der Übersicht
    list_display = ('id', 'user', 'created_at', 'get_meal_count', 'num_people', 'is_finalized')
    
    # Filter auf der rechten Seite
    list_filter = ('user', 'created_at', 'is_finalized')
    
    # Suchfeld (durchsucht Usernamen und den Freitext-Input)
    search_fields = ('user__username', 'user_input')
    
    # Sortierung
    ordering = ('-created_at',)
    
    # Gruppierung der Felder in der Bearbeitungsansicht
    fieldsets = (
        ('Basis-Informationen', {
            'fields': ('user', 'is_finalized')
        }),
        ('Planungs-Parameter', {
            'fields': ('num_people', 'num_meals', 'user_input')
        }),
        ('Konsolidierte Liste', {
            'classes': ('collapse',), # Einklappbar, da meist sehr lang
            'fields': ('consolidated_list',),
        }),
    )
    
    # Inlines: Zeigt die Meals direkt im MealPlan an
    inlines = [MealInline]

    # Custom Methode für die Anzahl der Meals in der Liste
    def get_meal_count(self, obj):
        return obj.meals.count()
    get_meal_count.short_description = "Anzahl Menüs"


@admin.register(Meal)
class MealAdmin(admin.ModelAdmin):
    list_display = ('title', 'meal_plan', 'order', 'is_locked')
    list_filter = ('meal_plan__user', 'is_locked')
    search_fields = ('title', 'description')
    inlines = [IngredientInline]


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ('name', 'amount', 'category', 'meal', 'is_purchased')
    list_filter = ('category', 'is_purchased', 'meal__meal_plan__user')
    search_fields = ('name',)