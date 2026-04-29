from django.contrib import admin

from .models import ChatLog


@admin.register(ChatLog)
class ChatLogAdmin(admin.ModelAdmin):
    list_display = ("id", "short_query", "short_answer", "created_at")
    list_display_links = ("id", "short_query")
    readonly_fields = ("created_at",)
    search_fields = ("query", "answer")
    ordering = ("-id",)

    @admin.display(description="query")
    def short_query(self, obj: ChatLog) -> str:
        return (obj.query[:40] + "…") if len(obj.query) > 40 else obj.query

    @admin.display(description="answer")
    def short_answer(self, obj: ChatLog) -> str:
        return (obj.answer[:40] + "…") if len(obj.answer) > 40 else obj.answer
