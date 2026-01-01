"""
Google Gemini Service - FREE Alternative to OpenAI
No payment required! Free tier: 1500 requests/day

Setup:
1. Get free API key: https://makersuite.google.com/app/apikey
2. Add to .env: GOOGLE_API_KEY=your-key-here
3. Install: pip install google-generativeai

No credit card required!
"""
from typing import List, Optional, Dict
import json
import google.generativeai as genai

from app.core.config import get_settings

settings = get_settings()


class GeminiDestinationService:
    """FREE AI recommendations using Google Gemini."""
    
    def __init__(self):
        """Initialize Gemini client."""
        genai.configure(api_key=settings.GOOGLE_API_KEY)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
    def get_destination_recommendations(
        self,
        destination: str,
        trip_duration_days: Optional[int] = None,
        interests: Optional[List[str]] = None
    ) -> Dict:
        """Get FREE AI-generated destination recommendations."""
        
        duration_text = f"{trip_duration_days} days" if trip_duration_days else "a few days"
        interests_text = f" with interests in {', '.join(interests)}" if interests else ""
        
        prompt = f"""You are a travel guide. A traveler is planning a trip to {destination} for {duration_text}{interests_text}.

Provide recommendations in JSON format with these sections:
1. destination: The destination name
2. overview: Brief 2-3 sentence overview
3. must_visit_places: Array of 5-7 top attractions with name, description, category, estimated_time
4. local_experiences: Array of 4-5 authentic activities with activity, description, best_time
5. food_recommendations: Array of 5-6 must-try dishes with dish, description, where_to_try
6. practical_tips: Array of 5+ useful tips
7. hidden_gems: Array of 3-5 lesser-known spots with name, description
8. best_neighborhoods: Array of 3-4 areas with name, vibe, good_for
9. budget_estimate: Object with daily_budget_low, daily_budget_mid, daily_budget_high

Respond ONLY with valid JSON. No markdown, just the JSON object."""

        try:
            response = self.model.generate_content(
                prompt,
                generation_config={'temperature': 0.7, 'top_p': 0.95}
            )
            
            recommendations = json.loads(response.text)
            
            return {
                "success": True,
                "destination": destination,
                "recommendations": recommendations
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to generate recommendations"
            }
    
    def get_quick_highlights(self, destination: str) -> Dict:
        """Get quick top-5 highlights - FREE!"""
        
        prompt = f"""Provide the top 5 must-visit places in {destination} as JSON:

{{
  "destination": "{destination}",
  "top_5_attractions": [
    {{"rank": 1, "name": "Name", "one_liner": "Why visit"}}
  ],
  "quick_tips": ["Tip 1", "Tip 2", "Tip 3"]
}}

Respond ONLY with JSON."""

        try:
            response = self.model.generate_content(prompt)
            highlights = json.loads(response.text)
            
            return {"success": True, "highlights": highlights}
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_itinerary_suggestion(
        self,
        destination: str,
        duration_days: int,
        pace: str = "moderate"
    ) -> Dict:
        """Generate FREE day-by-day itinerary."""
        
        prompt = f"""Create a {duration_days}-day itinerary for {destination} with {pace} pace.

Return JSON:
{{
  "destination": "{destination}",
  "duration_days": {duration_days},
  "pace": "{pace}",
  "itinerary": [
    {{
      "day": 1,
      "title": "Day theme",
      "morning": "Morning activity",
      "afternoon": "Afternoon activity",
      "evening": "Evening activity",
      "walking_distance": "Approx distance",
      "notes": "Tips"
    }}
  ]
}}

Respond ONLY with JSON."""

        try:
            response = self.model.generate_content(prompt)
            itinerary = json.loads(response.text)
            
            return {"success": True, "itinerary": itinerary}
            
        except Exception as e:
            return {"success": False, "error": str(e)}


# Singleton instance - FREE to use!
gemini_service = GeminiDestinationService()