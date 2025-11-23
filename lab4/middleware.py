from django.utils import translation
from django.utils.deprecation import MiddlewareMixin

class LanguageMiddleware(MiddlewareMixin):
    def process_request(self, request):
        language = request.session.get('django_language')
        if language:
            translation.activate(language)
            request.LANGUAGE_CODE = language