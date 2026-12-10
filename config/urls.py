from django.contrib import admin
from django.urls import path, include
from EntreprisesApp import views as entreprise_views
from ExpeditionsApp.api_views import  ExpeditionViewSet
from VehiculesApp.api_views import  VehiculeViewSet
from rest_framework.routers import DefaultRouter
from EntreprisesApp.api_views import  EntrepriseViewSet
from OffresApp.api_views import  OffreViewSet
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework.authtoken.views import obtain_auth_token
router=DefaultRouter()
router.register('expeditions',ExpeditionViewSet)
router.register('vehicules',VehiculeViewSet)
router.register('entreprises',EntrepriseViewSet)
router.register('offres',OffreViewSet)
urlpatterns = [
    path('api/',include(router.urls)),
    path('', entreprise_views.home, name='home'),
    path('home/', entreprise_views.home, name='home_alt'),
    path('admin/', admin.site.urls),
    path('i18n/', include('django.conf.urls.i18n')),
    path('expeditions/', include('ExpeditionsApp.urls')),
    path('entreprises/', include('EntreprisesApp.urls')),
    path('vehicules/', include('VehiculesApp.urls')),
    path('offres/', include('OffresApp.urls')),
    path('api-auth/', include('rest_framework.urls')),
    path('api/auth/jwt/', TokenObtainPairView.as_view()),
    path('api/auth/jwt/refresh/', TokenRefreshView.as_view()),
    path('api/auth/token/', obtain_auth_token),
]