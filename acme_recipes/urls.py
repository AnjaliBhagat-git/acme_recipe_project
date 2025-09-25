from django.contrib import admin
from django.urls import path
from django.views.decorators.csrf import csrf_exempt
from graphene_django.views import GraphQLView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.backends import TokenBackend
from django.http import JsonResponse
from django.contrib.auth import get_user_model


class PrivateGraphQLView(GraphQLView):
    def dispatch(self, request, *args, **kwargs):
        if getattr(request, 'user', None) and request.user.is_authenticated:
            return super().dispatch(request, *args, **kwargs)

        auth = request.META.get('HTTP_AUTHORIZATION', '') or request.META.get('Authorization', '')
        if auth.startswith('Bearer '):
            token = auth.split()[1]
            try:
                # Decode token to get user_id
                tb = TokenBackend(algorithm='HS256')
                data = tb.decode(token, verify=True)
                user_id = data.get('user_id') or data.get('user')
                User = get_user_model()
                user = User.objects.get(id=user_id)
                request.user = user
                return super().dispatch(request, *args, **kwargs)
            except Exception as e:
                return JsonResponse({'error': 'Invalid token: %s' % str(e)}, status=401)

        return JsonResponse({'error': 'Authentication required.'}, status=401)


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('graphql/', csrf_exempt(PrivateGraphQLView.as_view(graphiql=True))),
]
