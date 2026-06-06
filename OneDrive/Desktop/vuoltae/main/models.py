from django.db import models

class TodoItem(models.Model):
    text = models.CharField(max_length=255)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.text

class NewsItem(models.Model):
    title = models.CharField(max_length=500)
    derivation = models.TextField()      # short description
    language = models.CharField(max_length=2)   # 'en' or 'bn'
    created_at = models.DateTimeField(auto_now_add=True)

class WeirdKnowledge(models.Model):
    fact = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

class MotivationalQuote(models.Model):
    quote = models.TextField()
    author = models.CharField(max_length=255)
    language = models.CharField(max_length=2)
    created_at = models.DateTimeField(auto_now_add=True)