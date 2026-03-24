# recommendation_system.py - AI-Powered Recommendation System

import subprocess
import sys
import json
import random
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.markdown import Markdown

# Fix encoding for Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

console = Console()

# Sample product database
PRODUCTS = {
    "courses": [
        {"id": 1, "name": "Python for Beginners", "category": "programming", "difficulty": "beginner", "price": 49, "rating": 4.5, "tags": ["python", "coding", "beginner"]},
        {"id": 2, "name": "Advanced Machine Learning", "category": "ai", "difficulty": "advanced", "price": 99, "rating": 4.8, "tags": ["ml", "python", "advanced"]},
        {"id": 3, "name": "Web Development with Django", "category": "programming", "difficulty": "intermediate", "price": 79, "rating": 4.6, "tags": ["django", "python", "web"]},
        {"id": 4, "name": "Data Science Fundamentals", "category": "data", "difficulty": "beginner", "price": 59, "rating": 4.4, "tags": ["data", "python", "analytics"]},
        {"id": 5, "name": "React.js Complete Guide", "category": "programming", "difficulty": "intermediate", "price": 89, "rating": 4.7, "tags": ["react", "javascript", "frontend"]},
        {"id": 6, "name": "AWS Cloud Practitioner", "category": "cloud", "difficulty": "beginner", "price": 69, "rating": 4.5, "tags": ["aws", "cloud", "certification"]}
    ],
    "books": [
        {"id": 1, "name": "Clean Code", "category": "programming", "author": "Robert Martin", "price": 35, "rating": 4.9, "tags": ["coding", "best-practices"]},
        {"id": 2, "name": "The Pragmatic Programmer", "category": "programming", "author": "David Thomas", "price": 40, "rating": 4.8, "tags": ["coding", "best-practices"]},
        {"id": 3, "name": "Deep Learning", "category": "ai", "author": "Ian Goodfellow", "price": 70, "rating": 4.7, "tags": ["ml", "deep-learning"]},
        {"id": 4, "name": "Design Patterns", "category": "programming", "author": "Erich Gamma", "price": 45, "rating": 4.8, "tags": ["design", "architecture"]},
        {"id": 5, "name": "Python Crash Course", "category": "programming", "author": "Eric Matthes", "price": 30, "rating": 4.6, "tags": ["python", "beginner"]}
    ],
    "movies": [
        {"id": 1, "name": "Inception", "genre": "Sci-Fi", "year": 2010, "rating": 4.8, "tags": ["mind-bending", "action"]},
        {"id": 2, "name": "The Matrix", "genre": "Sci-Fi", "year": 1999, "rating": 4.7, "tags": ["action", "philosophical"]},
        {"id": 3, "name": "Interstellar", "genre": "Sci-Fi", "year": 2014, "rating": 4.9, "tags": ["space", "emotional"]},
        {"id": 4, "name": "The Dark Knight", "genre": "Action", "year": 2008, "rating": 4.9, "tags": ["superhero", "drama"]},
        {"id": 5, "name": "Pulp Fiction", "genre": "Crime", "year": 1994, "rating": 4.8, "tags": ["cult", "classic"]}
    ]
}

class RecommendationSystem:
    """AI-Powered Recommendation System"""
    
    def __init__(self, model="llama2"):
        self.model = model
        self.user_history = []
        self.user_preferences = {}
        
    def call_ollama(self, prompt):
        """Call Ollama with the prompt"""
        try:
            result = subprocess.run(
                ['ollama', 'run', self.model],
                input=prompt,
                capture_output=True,
                text=True,
                encoding='utf-8',
                timeout=90
            )
            if result.returncode != 0:
                return f"Error: {result.stderr}"
            return result.stdout.strip()
        except subprocess.TimeoutExpired:
            return "Error: Request timed out"
        except Exception as e:
            return f"Error: {str(e)}"
    
    def get_user_preferences(self, user_input):
        """Extract user preferences from natural language"""
        prompt = f"""Analyze this user input and extract preferences for recommendations:

User: {user_input}

Extract:
1. Interests (programming, AI, web development, etc.)
2. Skill level (beginner, intermediate, advanced)
3. Price range if mentioned
4. Category preference (courses/books/movies)
5. Any specific requirements

Return as JSON format:
{{
    "interests": [],
    "skill_level": "",
    "price_range": {{"min": 0, "max": 0}},
    "category": "",
    "requirements": ""
}}"""
        
        response = self.call_ollama(prompt)
        try:
            # Try to parse JSON
            import json
            # Find JSON in response
            start = response.find('{')
            end = response.rfind('}') + 1
            if start != -1 and end != 0:
                json_str = response[start:end]
                return json.loads(json_str)
        except:
            pass
        return {"interests": [], "skill_level": "beginner", "category": "courses"}
    
    def get_recommendations(self, preferences, category="courses"):
        """Get AI-powered recommendations"""
        items = PRODUCTS.get(category, PRODUCTS["courses"])
        
        # Create prompt for AI reasoning
        prompt = f"""You are a recommendation engine. Based on user preferences, recommend items from the catalog.

User Preferences:
{json.dumps(preferences, indent=2)}

Available Items:
{json.dumps(items[:10], indent=2)}

Provide:
1. **Top 3 Recommendations**: List the best matches with reasoning
2. **Why These Match**: Explain why each item fits the user
3. **Alternative Suggestions**: Other items they might like
4. **Personalized Message**: A friendly recommendation message

Format your response in a helpful, conversational style."""
        
        return self.call_ollama(prompt)
    
    def explain_recommendation(self, item, user_prefs):
        """Explain why an item was recommended"""
        prompt = f"""Explain why this item is a good recommendation for the user.

Item: {item}
User Preferences: {json.dumps(user_prefs, indent=2)}

Provide a short, friendly explanation (2-3 sentences) about why this matches their interests."""
        
        return self.call_ollama(prompt)
    
    def handle_cold_start(self):
        """Handle new user with no history"""
        prompt = """You are a friendly recommendation assistant. A new user needs help finding content.
        Ask 3-4 questions to understand their interests, skill level, and preferences.
        Be conversational and helpful."""
        
        return self.call_ollama(prompt)

class ColdStartHandler:
    """Handle new user onboarding"""
    
    def __init__(self):
        self.questions = [
            "What are you interested in learning or exploring? (e.g., programming, AI, web development)",
            "What's your experience level? (beginner, intermediate, advanced)",
            "Do you prefer courses, books, or movies?",
            "What's your budget? (low, medium, high, or no preference)"
        ]
        self.answers = []
    
    def get_next_question(self):
        if len(self.answers) < len(self.questions):
            return self.questions[len(self.answers)]
        return None
    
    def add_answer(self, answer):
        self.answers.append(answer)
    
    def get_preferences(self):
        if len(self.answers) >= 4:
            return {
                "interests": [self.answers[0]],
                "skill_level": self.answers[1].lower(),
                "category": self.answers[2].lower() if "course" in self.answers[2].lower() else "courses",
                "budget": self.answers[3]
            }
        return {}

def main():
    console.print(Panel.fit("[bold cyan]🎯 AI Recommendation System[/bold cyan]", border_style="cyan"))
    console.print("[dim]Personalized recommendations powered by AI reasoning[/dim]\n")
    
    # Check Ollama
    try:
        subprocess.run(['ollama', 'list'], capture_output=True, check=True)
        console.print("[green]✅ Ollama is running[/green]")
    except:
        console.print("[red]❌ Ollama not found![/red]")
        return
    
    # Choose model
    console.print("\n[bold]Available models:[/bold]")
    console.print("  [cyan]llama2[/cyan] - Good for reasoning (recommended)")
    console.print("  [cyan]mistral[/cyan] - Fast and good quality")
    console.print("  [cyan]phi[/cyan] - Fast and lightweight")
    
    model = Prompt.ask("Choose model", default="llama2")
    recommender = RecommendationSystem(model)
    
    # Main menu
    while True:
        console.print("\n[bold cyan]" + "=" * 50 + "[/bold cyan]")
        console.print("[bold]Recommendation System Menu[/bold]")
        console.print("[cyan]1[/cyan] - Get Personalized Recommendations")
        console.print("[cyan]2[/cyan] - Browse Categories")
        console.print("[cyan]3[/cyan] - Cold Start Assistant (New User)")
        console.print("[cyan]4[/cyan] - View Popular Items")
        console.print("[cyan]5[/cyan] - Explain a Recommendation")
        console.print("[cyan]q[/cyan] - Quit")
        console.print("[bold cyan]" + "=" * 50 + "[/bold cyan]")
        
        choice = Prompt.ask("Select option", choices=["1", "2", "3", "4", "5", "q"], default="1")
        
        if choice == "q":
            console.print("\n[green]👋 Thank you for using the recommendation system![/green]")
            break
        
        elif choice == "1":
            console.print("\n[bold cyan]🎯 Personalized Recommendations[/bold cyan]")
            console.print("[dim]Tell me what you're interested in...[/dim]")
            user_input = Prompt.ask("Your interests")
            
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
                task = progress.add_task("[cyan]Analyzing preferences...", total=None)
                prefs = recommender.get_user_preferences(user_input)
                progress.update(task, completed=True)
            
            console.print("\n[green]📊 Understanding your preferences...[/green]")
            console.print(json.dumps(prefs, indent=2))
            
            category = prefs.get("category", "courses")
            if category not in PRODUCTS:
                category = "courses"
            
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
                task = progress.add_task("[cyan]Finding recommendations...", total=None)
                recommendations = recommender.get_recommendations(prefs, category)
                progress.update(task, completed=True)
            
            console.print("\n[bold green]🎯 Your Personalized Recommendations:[/bold green]")
            console.print(Markdown(recommendations))
            
        elif choice == "2":
            console.print("\n[bold cyan]📚 Browse Categories[/bold cyan]")
            table = Table(title="Available Categories")
            table.add_column("Category", style="cyan")
            table.add_column("Items Count")
            for cat, items in PRODUCTS.items():
                table.add_row(cat.capitalize(), str(len(items)))
            console.print(table)
            
            cat_choice = Prompt.ask("Select category", choices=list(PRODUCTS.keys()), default="courses")
            
            # Display items
            table = Table(title=f"{cat_choice.capitalize()} Catalog")
            table.add_column("ID", style="cyan")
            table.add_column("Name", style="green")
            table.add_column("Details")
            
            for item in PRODUCTS[cat_choice][:10]:
                if cat_choice == "courses":
                    details = f"{item['difficulty']} | ⭐ {item['rating']} | ${item['price']}"
                elif cat_choice == "books":
                    details = f"{item['author']} | ⭐ {item['rating']} | ${item['price']}"
                else:
                    details = f"{item['genre']} | {item['year']} | ⭐ {item['rating']}"
                table.add_row(str(item['id']), item['name'][:30], details)
            
            console.print(table)
            
            if Confirm.ask("Get recommendations based on what you see?"):
                user_input = f"I like {cat_choice} and I'm interested in {PRODUCTS[cat_choice][0]['name']}"
                with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
                    task = progress.add_task("[cyan]Generating recommendations...", total=None)
                    prefs = recommender.get_user_preferences(user_input)
                    recs = recommender.get_recommendations(prefs, cat_choice)
                    progress.update(task, completed=True)
                console.print(Markdown(recs))
        
        elif choice == "3":
            console.print("\n[bold cyan]👋 Cold Start Assistant[/bold cyan]")
            console.print("[dim]I'll ask a few questions to understand what you like...[/dim]\n")
            
            handler = ColdStartHandler()
            while True:
                question = handler.get_next_question()
                if not question:
                    break
                answer = Prompt.ask(question)
                handler.add_answer(answer)
            
            prefs = handler.get_preferences()
            console.print("\n[green]✅ Thanks! Here's what I learned:[/green]")
            console.print(json.dumps(prefs, indent=2))
            
            category = prefs.get("category", "courses")
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
                task = progress.add_task("[cyan]Finding recommendations...", total=None)
                recs = recommender.get_recommendations(prefs, category)
                progress.update(task, completed=True)
            
            console.print("\n[bold green]🎯 Based on your answers, here are my recommendations:[/bold green]")
            console.print(Markdown(recs))
        
        elif choice == "4":
            console.print("\n[bold cyan]🔥 Popular Items[/bold cyan]")
            
            for category, items in PRODUCTS.items():
                console.print(f"\n[bold]{category.capitalize()} - Top Rated:[/bold]")
                sorted_items = sorted(items, key=lambda x: x.get('rating', 0), reverse=True)[:3]
                for item in sorted_items:
                    console.print(f"  • {item['name']} (⭐ {item.get('rating', 'N/A')})")
        
        elif choice == "5":
            console.print("\n[bold cyan]💡 Explain a Recommendation[/bold cyan]")
            console.print("Select an item to get an explanation of why it's recommended")
            
            # Show categories
            cat_choice = Prompt.ask("Category", choices=list(PRODUCTS.keys()), default="courses")
            
            # Show items in category
            items = PRODUCTS[cat_choice]
            for i, item in enumerate(items[:5], 1):
                console.print(f"{i}. {item['name']}")
            
            item_choice = Prompt.ask("Select item number", default="1")
            try:
                selected = items[int(item_choice) - 1]
                
                # Get user preferences
                user_input = Prompt.ask("What are you interested in? (e.g., learning Python, data science)")
                with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
                    task = progress.add_task("[cyan]Analyzing...", total=None)
                    prefs = recommender.get_user_preferences(user_input)
                    explanation = recommender.explain_recommendation(selected['name'], prefs)
                    progress.update(task, completed=True)
                
                console.print(f"\n[bold green]Why we recommended {selected['name']}:[/bold green]")
                console.print(explanation)
            except:
                console.print("[red]Invalid selection[/red]")
        
        input("\n[dim]Press Enter to continue...[/dim]")

if __name__ == "__main__":
    main()