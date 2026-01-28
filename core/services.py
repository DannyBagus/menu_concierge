import os
import json
import re
import google.generativeai as genai
from openai import OpenAI
from dotenv import load_dotenv


load_dotenv()

# --- AI SERVICE ---
class AIService:
    def __init__(self):
        # Zentrale Steuerung über die .env (openai oder gemini)
        self.provider = os.getenv("AI_PROVIDER", "gemini").lower()
        
        if self.provider == "gemini":
            api_key = os.getenv("GEMINI_API_KEY")
            if not api_key:
                raise ValueError("GEMINI_API_KEY fehlt in der .env")
            genai.configure(api_key=api_key)
            self.model_name = 'models/gemini-2.0-flash-lite'
            self.client = genai.GenerativeModel(self.model_name)
        else:
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY fehlt in der .env")
            self.client = OpenAI(api_key=api_key)
            self.model_name = 'gpt-4o-mini'

    def get_json_from_ai(self, prompt):
        """
        Interne Hilfsmethode, die den API-Call abstrahiert und 
        sauberes JSON zurückgibt.
        """
        if self.provider == "gemini":
            response = self.client.generate_content(prompt)
            raw_text = response.text
        else:
            # OpenAI bietet einen expliziten JSON-Modus
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"}
            )
            raw_text = response.choices[0].message.content

        # Robustes Cleaning für Markdown-Blöcke (hauptsächlich für Gemini)
        clean_json = raw_text.replace('```json', '').replace('```', '').strip()
        
        try:
            return json.loads(clean_json)
        except json.JSONDecodeError:
            # Fallback: Suche nach dem ersten { und letzten }
            match = re.search(r'\{.*\}', clean_json, re.DOTALL)
            if match:
                return json.loads(match.group(0))
            raise ValueError(f"KI lieferte kein gültiges JSON: {raw_text}")

    def generate_menu(self, num_people, num_meals, user_input):
        prompt = f"""
        Erstelle einen Menüplan für {num_meals} Mahlzeiten für {num_people} Personen.
        Zusätzliche Wünsche: {user_input}
        
        Antworte NUR im folgenden JSON-Format:
        {{
            "meals": [
                {{
                    "title": "Gericht Name",
                    "description": "Kurze Beschreibung",
                    "recipe": "Schritt für Schritt Anleitung",
                    "ingredients": [
                        {{"name": "Zutat", "amount": "Menge", "category": "Gemüse"}}
                    ]
                }}
            ]
        }}
        """
        return self.get_json_from_ai(prompt)

    def swap_single_meal(self, meal_title, num_people, user_input, meal_plan_context):
        prompt = f"""
        Der aktuelle Menüplan für {num_people} Personen besteht aus: {meal_plan_context}.
        Die ursprünglichen Wünsche waren: {user_input}.
        
        Ersetze nun das spezifische Gericht "{meal_title}" durch eine passende Alternative, 
        die nicht bereits im Plan enthalten ist.
        
        Antworte NUR im JSON-Format für exakt EIN Gericht:
        {{
            "meals": [
                {{
                    "title": "Neues Gericht Name",
                    "description": "Beschreibung",
                    "recipe": "Anleitung",
                    "ingredients": [
                        {{"name": "Zutat", "amount": "Menge", "category": "Kategorie"}}
                    ]
                }}
            ]
        }}
        """
        return self.get_json_from_ai(prompt)

    def consolidate_shopping_list(self, raw_ingredients_text):
        prompt = f"""
        Hier ist eine Liste von Zutaten aus verschiedenen Rezepten:
        {raw_ingredients_text}

        Führe identische oder sehr ähnliche Zutaten zusammen. 
        Regeln:
        1. Addiere Mengen mit gleichen Einheiten.
        2. Rechne unterschiedliche Einheiten um (z.B. 500g und 2 Stück) in sinnvolle einkaufbare Mengeneinheiten.
        3. Entferne unnötige Beschreibungen in Klammern.
        4. Gruppiere alles in Supermarkt-Kategorien (Gemüse, Backwaren, Molkerei, Fleisch, Gewürze, Sonstiges).

        Antworte NUR im JSON-Format:
        {{
            "consolidated_list": [
                {{"name": "Zutat", "amount": "Gesamtmenge", "category": "Kategorie"}}
            ]
        }}
        """
        return self.get_json_from_ai(prompt)
    
