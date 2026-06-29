from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.hashers import make_password, check_password

class Task(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        DONE = "DONE", "Done"

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    weight = models.IntegerField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )

    def __str__(self):
        return self.title

    def start(self):
        self.status = self.Status.IN_PROGRESS
        self.save(update_fields=["status"])

    def mark_as_done(self):
        self.status = self.Status.DONE
        self.save(update_fields=["status"])

    def configure(self, **kwargs):
        for field in ["title", "description", "status"]:
            if field in kwargs:
                setattr(self, field, kwargs[field])
        self.save()

    def remove(self):
        self.delete()


class Step(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        DONE = "DONE", "Done"

    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="steps")
    title = models.CharField(max_length=255)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    order = models.PositiveIntegerField()

    class Meta:
        ordering = ["order"]
        unique_together = ("task", "order")

    def __str__(self):
        return self.title

    def mark_as_done(self):
        self.status = self.Status.DONE
        self.save(update_fields=["status"])

    def configure(self, **kwargs):
        for field in ["title", "status", "order"]:
            if field in kwargs:
                setattr(self, field, kwargs[field])
        self.save()

    def remove(self):
        self.delete()

class ToDoUser(AbstractUser):
    tasks = models.ManyToManyField("Task", related_name="users", blank=True)

    def set_password(self, raw_password):
        self.password = make_password(raw_password)
        self.save(update_fields=["password"])

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)

    def change_password(self, old_password, new_password):
        if self.check_password(old_password):
            self.set_password(new_password)
            return True
        return False

    def add_task(self, task):
        self.tasks.add(task)

    def remove_task(self, task):
        self.tasks.remove(task)

    def clear_tasks(self):
        self.tasks.clear()
