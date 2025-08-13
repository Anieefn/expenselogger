from django.contrib.auth.models import User
from django.db import models

class Loggerbook(models.Model):
    userid = models.ForeignKey(User, on_delete=models.CASCADE)
    shop = models.CharField(max_length=100)
    category = models.CharField(max_length=100)
    price = models.FloatField()
    date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.userid.username} - {self.category} - ₹{self.price} on {self.date}"