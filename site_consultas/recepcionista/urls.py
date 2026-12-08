from django.urls import path

from . import views


app_name = 'recepcionista'

urlpatterns = [
    path('painel/', views.painel, name='painel'),
    path('', views.lista_recepcionistas, name='lista_recepcionistas'),
    path('adicionar/', views.adicionar_recepcionista, name='adicionar_recepcionista'),
    path('<int:id>/', views.detalhar_recepcionista, name='detalhar_recepcionista'),
    path('<int:id>/editar/', views.editar_recepcionista, name='editar_recepcionista'),
    path('<int:id>/excluir/', views.excluir_recepcionista, name='excluir_recepcionista'),
]
