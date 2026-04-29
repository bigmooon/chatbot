from django.db import models


class ChatLog(models.Model):
    query = models.TextField()
    answer = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]

    def __str__(self) -> str:
        preview = self.query[:30].replace("\n", " ")
        return f"[{self.id}] {preview}"
