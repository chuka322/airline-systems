import random
import string

class FirstTimeVisitorMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        
        # Don't show promo on first visit anymore
        # We'll show it after registration instead
        
        return response