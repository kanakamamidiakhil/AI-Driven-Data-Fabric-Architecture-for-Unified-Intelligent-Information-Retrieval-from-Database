from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from .ai_service import AIAnalyticsService

@require_http_methods(["GET", "POST"])
def analytics_dashboard(request):
    """Main dashboard view"""
    return render(request, 'datafabric/dashboard.html')

@csrf_exempt
@require_http_methods(["POST"])
def analyze_query(request):
    """API endpoint to process natural language queries"""
    
    try:
        data = json.loads(request.body)
        user_question = data.get('question', '')
        
        if not user_question:
            return JsonResponse({
                'success': False,
                'error': 'Question is required'
            }, status=400)
        
        # Initialize AI service and analyze
        ai_service = AIAnalyticsService()
        result = ai_service.analyze(user_question)
        
        return JsonResponse(result)
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)