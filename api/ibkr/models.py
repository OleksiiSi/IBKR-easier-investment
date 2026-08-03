from django.db import models


class IBKRAccount(models.Model):
    id = models.SmallAutoField(primary_key=True)
    account_id = models.CharField(max_length=32, unique=True)

    def __str__(self) -> str:
        return self.account_id
