from django.urls import path
import To_do_list.views as views

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("my/", views.my_page_view, name="my_page"),
    path("add-task/", views.add_task_view, name="add_task"),
    path("task/<int:task_id>/status/<str:new_status>/", views.update_task_status_view, name="update_task_status"),
    path("task/<int:task_id>/delete/", views.delete_task_view, name="delete_task"),
]
